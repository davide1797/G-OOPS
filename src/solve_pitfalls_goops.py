
from pathlib import Path
from rdflib import Graph
import requests
import csv
import json
import re
from openai import OpenAI
from rdflib import Graph, Namespace
import sys


OPENROUTER_API_KEY="***"
GOOPS_FILE = "g-oops filled.rdf"
NS = Namespace("http://www.semanticweb.org/g-oops#")

def query_goops(ontology_file, ontology, pitfall):
    g = Graph()

    try:
        g.parse(ontology_file)

    except Exception as e:
        print("Error:", e)
        sys.exit(1)

    query = f"""
        PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
        PREFIX dcterms: <http://purl.org/dc/terms/>
        PREFIX ns1: <https://vocab.methodandstructure.com/ibis#>
        PREFIX foaf: <https://xmlns.com/foaf/spec/#>
        PREFIX eval: <http://purl.org/net/EvaluationResult#>
        PREFIX ns: <{NS}>

        SELECT DISTINCT
            ?Correction
            ?CorrectionType
            ?Statement
            ?SubjectName
            ?PredicateName
            ?ObjectName

        WHERE {{

            ?Pitfall rdf:type ns:Pitfall .

            FILTER(CONTAINS(STR(?Pitfall), "{pitfall}"))

            {{
                SELECT ?PitfallPresence ?Correction
                WHERE {{
                    ?PitfallPresence ns1:concerns ?Pitfall .

                    FILTER NOT EXISTS {{
                        ?Scan ns:contains ?PitfallPresence ;
                            rdf:type eval:Evaluation ;
                            ns:scan ns:{ontology} .
                    }}

                    ?Correction dcterms:subject ?PitfallPresence .
                }}
                LIMIT 10
            }}

            ?Correction rdf:type ?CorrectionType .

            ?Correction ns:includes ?Statement .

            ?Statement rdf:type rdf:Statement ;
                    rdf:subject ?Subject ;
                    rdf:predicate ?Predicate ;
                    rdf:object ?Object .

            ?Subject foaf:term_name ?SubjectName .
            ?Predicate foaf:term_name ?PredicateName .
            ?Object foaf:term_name ?ObjectName .
        }}
            
        """
    try:
        results = g.query(query)

        rows = []

        for res in results:
            rows.append([
                str(res.Correction.split("#")[1]),
                str(res.CorrectionType.split("#")[1]),
                str(res.Statement.split("#")[1]),
                str(res.SubjectName),
                str(res.PredicateName),
                str(res.ObjectName)
            ])
        return rows
    except Exception as e:
        print("Error in the SPARQL query:", e)

def load_ontology_graph(file_path):
    graph = Graph()
    graph.parse(str(file_path))
    return graph

def get_pitfalls(ontology_name):
    scanned_file = Path("oops_results") / f"{ontology_name}/{ontology_name}_oops_results.csv"

    scanned_pitfalls = read_pitfalls(scanned_file)
    return scanned_pitfalls

def read_pitfalls(file_path):
    with open(file_path, "r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file, delimiter=";")
        return list(reader)


def normalize_pitfall(pitfall):
    return re.sub(r"^P", "", pitfall.strip(), flags=re.IGNORECASE)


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

    #print(response)

    return response.json()["choices"][0]["message"]["content"]


def create_prompt(ontology_graph, ontology_name, missing_pitfalls):
    ontology_content = ontology_graph.serialize(format="turtle")

    for pitfall in missing_pitfalls:
        pitfall_code = pitfall["Pitfall"]
        goops_content = query_goops(GOOPS_FILE, ontology_name, pitfall_code)

    pitfalls_content = json.dumps(
        missing_pitfalls,
        indent=2,
        ensure_ascii=False
    )
    prompt = f"""
You are an expert in OWL ontology engineering.

Your task is to solve the missing pitfalls listed below
into the provided ontology, with some given examples of positive/negative corrections taken from other ontologies.

ONTOLOGY:
{ontology_content}

PITFALLS:
{pitfalls_content}

EXAMPLES (ID_Correction, Positive/Negative, ID_Statement, Subject, Predicate, Object):
{goops_content}

INSTRUCTIONS:

1. Analyze the ontology structure and identify how each 
   pitfall can be solved.

2. For each pitfall, generate the necessary OWL/RDF axioms
   that solves the pitfall. If you find multiple elements involved, generate the axioms to solve only the first one.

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

Pitfall;Axioms;Correct (empty)

Each row must represent one axiom modification.
If multiple modifications are needed for one pitfall,
concat them and separe them with a dot, as in Turtle. Avoid ; or , to summarise triples, use only the dot to separate.

Do not include Markdown code fences, explanations,
or any text outside the CSV.

Do not invent pitfall identifiers outside the supplied list.
"""
    return prompt


def solve_pitfalls(ontology_graph, ontology_name, pitfalls, oracle):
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
    
    if not pitfalls:
        print("No missing pitfalls to introduce.")
        return None

    prompt = create_prompt(ontology_graph, ontology_name, pitfalls)
    
    print("Solving ontology pitfalls with Oracle...")

    if local:
        generated_csv = ask_local(prompt, model)    
    else:
        generated_csv = ask_openrouter(prompt, model)

    #print(generated_csv)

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


def solve(input_path, oracle):

    input_file = Path("ontologies") / input_path

    if not input_file.exists():
        print("Error: OWL file not found.")
        return

    try:
        print("1. Loading ontology...")
        ontology_graph = load_ontology_graph(input_file)

        print("2. Reading pitfalls...")
        pitfalls = get_pitfalls(input_file.stem)

        print("3. Solving ontology pitfalls...")
        generated_csv = solve_pitfalls(ontology_graph, input_path.split("/")[0], pitfalls, oracle)
        
        if not generated_csv:
            return

        print("4. Saving generated modifications...")

        output_file = (
            Path("goops_results") / f"{input_file.stem}" /
            f"{input_file.stem}_solutions_{oracle}.csv"
        )

        save_results(generated_csv, output_file)

        print("Solution plan generated successfully.")

    except requests.exceptions.RequestException as e:
        print(f"OpenRouter communication error: {e}")
    
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    models = ["nvidia", "flinth", "gemma", "qwen", "gpt"]
    ontologies = ["agento/agento.rdf", "ceon/ceon.rdf", "dul/dul.rdf", 
                  "eventour/eventour.rdf", "ishikawa-diagram-ontology/ishikawa-diagram-ontology.rdf", "k-hub/k-hub.rdf", 
                  "miao/miao.rdf", "modsci/modsci.rdf", "onto-harms/onto-harms.rdf",
                  "ontopfas/ontopfas.rdf", "ontopret/ontopret.rdf", "pizza/pizza.rdf", 
                  "pko/pko.rdf", "polo/polo.rdf", "rml-core/rml-core.rdf", 
                  "rtskg/rtskg.rdf", "ship/ship.rdf", "vibe/vibe.rdf", 
                  "wear4pdmove/wear4pdmove.rdf"]
    #for ontology in ontologies:
    #    for model in models:
    #        solve(ontology, model)
    
    

    