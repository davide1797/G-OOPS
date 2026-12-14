import requests
import csv
import xml.etree.ElementTree as ET
from pathlib import Path
from urllib.parse import unquote
from rdflib import Graph, URIRef
from rdflib.namespace import RDFS, SKOS
import re
from lxml import etree


OOPS_URL = "https://oops.linkeddata.es/rest"
#OOPS_URL = "http://localhost:8080/OOPS/rest/"


def read_ontology(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return file.read()

def create_oops_request(ontology_content, pitfalls=""):
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<OOPSRequest>
    <OntologyUrl></OntologyUrl>
    <OntologyContent><![CDATA[{ontology_content}]]></OntologyContent>
    <Pitfalls>{pitfalls}</Pitfalls>
    <OutputFormat>XML</OutputFormat>
</OOPSRequest>
"""

def submit_to_oops(ontology_content):
    xml_request = create_oops_request(ontology_content)

    response = requests.post(
        OOPS_URL,
        data=xml_request.encode("utf-8"),
        headers={"Content-Type": "application/xml; charset=UTF-8"},
        timeout=3000
    )

    print("HTTP status:", response.status_code)
    print("Response:", response.text[:5000])

    return response.text

def submit_to_oops2(ontology_content, pitfalls=""):
    print("Lunghezza ontologia:", len(ontology_content))
    print("Inizio ontologia:")
    print(repr(ontology_content[:500]))
    print("Fine ontologia:")
    print(repr(ontology_content[-300:]))
    xml_request = create_oops_request(
        ontology_content, pitfalls
    )

    etree.fromstring(xml_request.encode("utf-8"))

    response = requests.post(
        OOPS_URL,
        data=xml_request.encode("utf-8"),
        headers={
            "Content-Type": "application/xml; charset=UTF-8"
        },
        timeout=(15, 300),
        allow_redirects=False
    )

    print("HTTP:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))

    response.raise_for_status()

    if "text/html" in response.headers.get("Content-Type", ""):
        raise RuntimeError(
            "OOPS! ha restituito HTML invece dei risultati XML:\n"
            + response.text[:1000]
        )

    etree.fromstring(response.content)
    print("HTTP:", response.status_code)
    print("Content-Type:", response.headers.get("Content-Type"))
    print("Risposta OOPS! (primi 5000 caratteri):")
    print(response.text[:5000])
    return response.text


def get_local_name(tag):
    return tag.split("}")[-1]


def load_ontology_graph(file_path):
    graph = Graph()
    graph.parse(file_path)
    return graph


def extract_elements(pitfall, ontology_graph):
    elements = []

    for element in pitfall.iter():
        if get_local_name(element.tag) == "AffectedElement":
            if element.text:
                uri = element.text.strip()

                labels = list(
                    ontology_graph.objects(URIRef(uri), RDFS.label)
                )

                if not labels:
                    labels = list(
                        ontology_graph.objects(URIRef(uri), SKOS.prefLabel)
                    )

                if labels:
                    label = str(labels[0])
                else:
                    label = unquote(
                        re.split(r"[/#]", uri.rstrip("/"))[-1]
                    )

                if label not in elements:
                    elements.append(label)

    return ", ".join(elements)


def parse_oops_results(xml_response, ontology_graph):
    root = ET.fromstring(xml_response)

    results = []

    for pitfall in root.iter():
        if get_local_name(pitfall.tag) != "Pitfall":
            continue

        data = {}

        for child in pitfall:
            tag = get_local_name(child.tag)

            if tag in ["Code", "Name", "Description"]:
                data[tag] = "".join(child.itertext()).strip()

        code = data.get("Code", "")
        name = data.get("Name", "")
        description = data.get("Description", "")

        code = re.sub(r"^P", "", code, flags=re.IGNORECASE)

        elements = extract_elements(pitfall, ontology_graph)

        results.append({
            "Pitfall": code,
            "Description": description or name,
            "Elements": elements
        })

    return results


def export_to_csv(results, output_file):
    with open(output_file, "w", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["Pitfall", "Description", "Elements"],
            delimiter=";"
        )

        writer.writeheader()
        writer.writerows(results)

    print(f"\nCSV generated successfully: {output_file}")


def scan(ontology, output_path=None):
    model = "flinth"
    input_file = Path(f"ontologies/{ontology}/{ontology}.rdf")

    if not input_file.exists():
        print("Error: TTL file not found.")
        return

    if output_path is None:
        output_file = "oops_results/" + input_file.stem + "_oops_results.csv"
        output_file = Path(output_file)
        output_file.parent.mkdir(parents=True, exist_ok=True)

    try:
        print("1. Reading the ontology...")
        ontology = read_ontology(input_file)

        print("2. Loading RDF graph...")
        ontology_graph = load_ontology_graph(input_file)

        print("3. OOPS scanning...")
        response = submit_to_oops(ontology)

        print("4. Processing results...")
        results = parse_oops_results(response, ontology_graph)

        print(f"Found pitfalls: {len(results)}")

        print("5. Creating CSV...")
        export_to_csv(results, output_file)

    except requests.exceptions.RequestException as e:
        print(f"Error when sending to OOPS: {e}")

    except ET.ParseError as e:
        print(f"Error during XML parsing: {e}")

    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    scan("ceon")
