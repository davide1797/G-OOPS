
from pathlib import Path
from rdflib import Graph
import requests
import csv
import json
import re
from openai import OpenAI


OPENROUTER_API_KEY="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"


def load_ontology_graph(file_path):
    graph = Graph()
    graph.parse(str(file_path))
    return graph


def read_pitfalls(file_path):
    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")
        return list(reader)


def normalize_pitfall(pitfall):
    return re.sub(r"^P", "", pitfall.strip(), flags=re.IGNORECASE)


def get_missing_pitfalls(ontology_name):
    scanned_file = Path("oops_results") / f"{ontology_name}_oops_results.csv"
    all_pitfalls_file = Path("pitfalls.csv")

    scanned_pitfalls = read_pitfalls(scanned_file)
    all_pitfalls = read_pitfalls(all_pitfalls_file)

    scanned_ids = {
        normalize_pitfall(row["Pitfall"])
        for row in scanned_pitfalls
    }

    missing_pitfalls = [
        {
            "Pitfall": row["Pitfall"],
            "Description": row["Description"]
        }
        for row in all_pitfalls
        if normalize_pitfall(row["Pitfall"]) not in scanned_ids
    ]
    print(missing_pitfalls)
    return missing_pitfalls


def ask_local(prompt, model):
    client = OpenAI(
        base_url="http://localhost:11434/v1",
        api_key="ollama"
    )

    response = client.chat.completions.create(
        model=f"{model}",
        messages=[
            {
                "role": "user",
                "content": f"{prompt}"
            }
        ]
    )

    return response.choices[0].message.content

def ask_openrouter(prompt, model):
    response = requests.post(
        url="https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization": f"Bearer {OPENROUTER_API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": f"{model}",
            "messages": [
                {
                    "role": "system",
                    "content": prompt
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            "temperature": 0.2
        },
        timeout=300
    )

    response.raise_for_status()

    print(response)

    return response.json()["choices"][0]["message"]["content"]


def create_prompt(ontology_graph, missing_pitfalls):

    ontology_content = ontology_graph.serialize(format="turtle")

    pitfalls_content = json.dumps(
        missing_pitfalls,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
You are an expert in OWL ontology engineering.

Your task is to introduce the missing pitfalls listed below
into the provided ontology.

ONTOLOGY:
{ontology_content}

PITFALLS TO INTRODUCE:
{pitfalls_content}

INSTRUCTIONS:

1. Analyze the ontology structure and identify how each missing
   pitfall can be introduced.

2. For each pitfall, generate the necessary OWL/RDF axioms
   that introduce the pitfall.

3. Do not modify unrelated ontology elements.

4. Prefer minimal modifications.

5. Ensure that the generated axioms are syntactically valid
   and consistent with the existing ontology vocabulary.

6. When an axiom must be removed, indicate this explicitly.

8. Retain existing prefixes and namespaces intact in the generated axioms.

7. Use the following notation:
   + AXIOM means that the axiom must be introduced.
   - AXIOM means that the axiom must be removed.

OUTPUT FORMAT:

Return ONLY a valid CSV file.

Use semicolon (;) as the separator.

Use exactly these three columns:

Pitfall;Description;Axioms

Each row must represent one axiom modification.
If multiple modifications are needed for one pitfall,
use , to concat them.

Do not include Markdown code fences, explanations,
or any text outside the CSV.

Do not invent pitfall identifiers outside the supplied list.
"""

    return prompt


def inject_pitfalls(ontology_graph, missing_pitfalls, oracle):
    local = False
    if oracle == "nvidia":
        model = "nvidia/nemotron-3-ultra-550b-a55b:free"
    elif oracle == "flinth":
        model = "recursive/flint-v1.0:free"
    elif oracle == "gemma":
        model = "gemma4"
        local = True
    elif oracle == "qwen":
        model = "qwen3.5"
        local = True
    elif oracle == "gpt":
        model = "gpt-oss:20b"
        local = True
    
    if not missing_pitfalls:
        print("No missing pitfalls to introduce.")
        return None

    print(f"Missing pitfalls: {len(missing_pitfalls)}")

    prompt = create_prompt(ontology_graph, missing_pitfalls)

    print("Sending ontology and pitfalls to Oracle...")

    if local:
        generated_csv = ask_local(prompt, model)    
    else:
        generated_csv = ask_openrouter(prompt, model)

    print(generated_csv)

    generated_csv = re.sub(
        r"^```(?:csv)?\s*|\s*```$",
        "",
        generated_csv.strip(),
        flags=re.IGNORECASE
    )

    return generated_csv


def save_results(generated_csv, output_file):

    output_file = Path(output_file)
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, "w", encoding="utf-8-sig", newline="") as file:
        file.write(generated_csv.strip() + "\n")

    print(f"Generated CSV saved: {output_file}")


def inject(input_path, oracle):

    input_file = Path("ontologies") / input_path

    if not input_file.exists():
        print("Error: OWL file not found.")
        return

    try:
        print("1. Loading ontology...")
        ontology_graph = load_ontology_graph(input_file)

        print("2. Reading and comparing pitfalls...")
        missing_pitfalls = get_missing_pitfalls(input_file.stem)

        print(f"   Pitfalls to introduce: {len(missing_pitfalls)}")

        if not missing_pitfalls:
            print("No new pitfalls to introduce.")
            return

        print("3. Generating ontology modifications...")
        generated_csv = inject_pitfalls(ontology_graph, missing_pitfalls, oracle)

        if not generated_csv:
            return

        print("4. Saving generated modifications...")

        output_file = (
            Path("oops_injections") /
            f"{input_file.stem}_injections_{oracle}.csv"
        )

        save_results(generated_csv, output_file)

        print("Injection plan generated successfully.")

    except requests.exceptions.RequestException as e:
        print(f"OpenRouter communication error: {e}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    inject("wine/wine.rdf", "nvidia") 
    inject("wine/wine.rdf", "flinth")
    inject("wine/wine.rdf", "gemma")
    inject("wine/wine.rdf", "qwen")
    inject("wine/wine.rdf", "gpt")


    

    