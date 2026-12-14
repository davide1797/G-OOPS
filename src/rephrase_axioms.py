
from pathlib import Path
from rdflib import Graph
import requests
import pandas as pd
import re
from openai import OpenAI

def load_ontology_graph(file_path):
    graph = Graph()
    graph.parse(str(file_path))
    return graph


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

def create_prompt(ontology_graph, injection_file):

    ontology_content = ontology_graph.serialize(format="turtle")

    axioms = open(injection_file, "r", encoding="utf-8-sig").read()
    print(axioms)

    prompt = f"""
You are an expert in OWL ontology engineering.

Your task is to correctly rephrase the axioms by introducing the complete URIs
into the provided axioms. 

ONTOLOGY:
{ontology_content}

AXIOMS TO REPHRASE:
{axioms}

OUTPUT FORMAT:

Return only the axioms in RDF/XML.

"""

    return prompt


def urify(ontology_graph, injection_file):
    model = "gpt-oss:20b"
    prompt = create_prompt(ontology_graph, injection_file)

    print("Rephrasing ontology and pitfalls...")
    return ask_local(prompt, model)    


def rephrase_axioms(ontology, model):
    ontology_file = Path("ontologies")/f"{ontology}/{ontology}.rdf"
    print(ontology_file)
    injection_file = Path("oops_injections")/f"{ontology}/axioms/{ontology}_injections_{model}.ttl"

    if not ontology_file.exists():
        print("Error: OWL file not found.")
        return

    try:
        print("1. Loading ontology...")
        ontology_graph = load_ontology_graph(ontology_file)

        print("2. Rewriting ontology modifications...")
        generated_axioms = urify(ontology_graph, injection_file)

        print(generated_axioms)

    except requests.exceptions.RequestException as e:
        print(f"OpenRouter communication error: {e}")

    except Exception as e:
        print(f"Error: {e}")
            

if __name__ == "__main__":
    rephrase_axioms("pko", "flinth")


    

    