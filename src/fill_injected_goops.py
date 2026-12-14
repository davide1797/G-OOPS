from anyio import Path
import csv
from datetime import datetime, timezone
from rdflib import Graph, RDF, XSD, Literal, URIRef
from uuid import uuid4
from pathlib import Path

prefixes = {
    "base":  "http://www.semanticweb.org/g-oops#",
    "dc":    "http://purl.org/dc/elements/1.1/",
    "owl":   "http://www.w3.org/2002/07/owl#",
    "rdf":   "http://www.w3.org/1999/02/22-rdf-syntax-ns#",
    "xml":   "http://www.w3.org/XML/1998/namespace",
    "xsd":   "http://www.w3.org/2001/XMLSchema#",
    "owl1":  "https://www.w3.org/2002/07/owl#",
    "prov":  "http://www.w3.org/ns/prov#",
    "rdfs":  "http://www.w3.org/2000/01/rdf-schema#",
    "skos":  "http://www.w3.org/2004/02/skos/core#",
    "vann":  "http://purl.org/vocab/vann/",
    "terms": "http://purl.org/dc/terms/",
    "ibis":  "https://vocab.methodandstructure.com/ibis#",
    "foaf":  "https://xmlns.com/foaf/spec/#",
    "eval":  "http://purl.org/net/EvaluationResult#"
}

INTERACTION = URIRef(f"{prefixes['base']}Interaction")
SCAN = URIRef(f"{prefixes['eval']}Evaluation")
LANGUAGEMODEL = URIRef(f"{prefixes['base']}LanguageModel")
ONTOLOGYELEMENT = URIRef(f"{prefixes['base']}OntologyElement")
CLASS = URIRef(f"{prefixes['base']}Class")
PREDICATE = URIRef(f"{prefixes['base']}Predicate")
PITFALL = URIRef(f"{prefixes['base']}Pitfall")
PITFALLPRESENCE = URIRef(f"{prefixes['base']}PitfallPresence")
GENERATEDPITFALLPRESENCE = URIRef(f"{prefixes['base']}GeneratedPitfallPresence")
NATIVEPITFALLPRESENCE = URIRef(f"{prefixes['base']}NativePitfallPresence")
PROMPT = URIRef(f"{prefixes['base']}Prompt")
STATEMENT = URIRef(f"{prefixes['rdf']}Statement")
#CORRECTION = prefixes["base"] + "Correction"
POSITIVECORRECTION = URIRef(f"{prefixes['base']}PositiveCorrection")
NEGATIVECORRECTION = URIRef(f"{prefixes['base']}NegativeCorrection")
ONTOLOGY = URIRef(f"{prefixes['base']}Ontology")
ORACLE = URIRef(f"{prefixes['base']}Oracle")
OOPS = URIRef(f"{prefixes['base']}OOPS")

CONCERNS = URIRef(f"{prefixes['ibis']}concerns")
CONTAINS = URIRef(f"{prefixes['base']}contains")
EVALUATEDBY = URIRef(f"{prefixes['base']}evaluatedBy")
ISPARTOF = URIRef(f"{prefixes['terms']}isPartOf")
INCLUDES = URIRef(f"{prefixes['base']}includes")
INVOLVES = URIRef(f"{prefixes['terms']}involves")
OBJECT = URIRef(f"{prefixes['rdf']}object")
PREDICATE = URIRef(f"{prefixes['rdf']}predicate")
WASATTRIBUTEDTO = URIRef(f"{prefixes['prov']}wasAttributedTo")
WASGENERATEDBY = URIRef(f"{prefixes['prov']}wasGeneratedBy")
SCANS = URIRef(f"{prefixes['base']}scans")
SUBJECT = URIRef(f"{prefixes['rdf']}subject")
TERMS_SUBJECT = URIRef(f"{prefixes['terms']}subject")

DESCRIPTION = URIRef(f"{prefixes['terms']}description")
ENDEDATTIME = URIRef(f"{prefixes['prov']}endedAtTime")
ISSUBTRACTED = URIRef(f"{prefixes['base']}isSubtracted")
NAME = URIRef(f"{prefixes['foaf']}term_name")
PITFALL_CODE = URIRef(f"{prefixes['base']}pitfallCode")
PITFALL_DESCRIPTION = URIRef(f"{prefixes['base']}pitfallDescription")

def load_ontology(ontology):
    """Load an ontology from an RDFLib Graph or a file path."""

    if isinstance(ontology, Graph):
        graph = Graph()
        for triple in ontology:
            graph.add(triple)

        for prefix, namespace in ontology.namespaces():
            graph.bind(prefix, namespace)

        return graph

    graph = Graph()
    graph.parse(str(ontology))
    return graph

def fill_injected_goops(graph, ontologies, models):
    """Fill the G-OOPS ontology with corrections from the OOPS! results."""
    graph.add((OOPS, RDF.type, ORACLE))

    for ontology_name in ontologies:
        for model in models:
            print(f"Analysing {ontology_name} with {model}...")
            axioms_path = Path("oops_injections") / f"{ontology_name}/{ontology_name}_injections_{model}.csv"

            language_model = URIRef(f"{prefixes['base']}{model}")
            graph.add((language_model, RDF.type, LANGUAGEMODEL))

            prompt_generation = URIRef(f"{prefixes['base']}prompt_generation")
            graph.add((prompt_generation, RDF.type, PROMPT))

            prompt_correction = URIRef(f"{prefixes['base']}prompt_correction")
            graph.add((prompt_correction, RDF.type, PROMPT))

            # add interaction that raised the generation
            interaction_generation = URIRef(f"{prefixes["base"]}{uuid4()}")
            graph.add((interaction_generation, RDF.type, INTERACTION))
            graph.add((prompt_generation, ISPARTOF, interaction_generation))

            # add interaction that raised the correction
            interaction_correction = URIRef(f"{prefixes["base"]}{uuid4()}")
            graph.add((interaction_correction, RDF.type, INTERACTION))
            graph.add((prompt_correction, ISPARTOF, interaction_correction))

            # link language model to interactions
            graph.add((language_model, ISPARTOF, interaction_generation))
            graph.add((language_model, ISPARTOF, interaction_correction))

            with open(axioms_path, newline="", encoding="utf-8") as f:
                reader = csv.reader(f, delimiter=";")

                scan = URIRef(f"{prefixes["eval"]}{uuid4()}")
                ontology = URIRef(f"{prefixes['base']}{ontology_name}")
                model = URIRef(f"{prefixes['base']}{model}")

                # create a new scan instance
                graph.add((scan, RDF.type, SCAN))

                # add date of scan
                graph.add((scan, ENDEDATTIME, Literal(datetime.now(timezone.utc).isoformat(), datatype=XSD.dateTime)))

                # create a new ontology instance
                graph.add((ontology, RDF.type, ONTOLOGY))

                # add the scans property to link the scan to the ontology and model
                graph.add((scan, SCANS, ontology))

                # add source of the scan
                graph.add((scan, WASATTRIBUTEDTO, OOPS))

                # add the model used for generation
                graph.add((model, ISPARTOF, interaction_generation))
                graph.add((model, ISPARTOF, interaction_correction))  

                for row in reader:
                    code_column = row[0]
                    if "Pitfall" in code_column:
                        continue  # Skip the header row
                    axioms_column = row[1]
                    correction_column = row[2]

                    isSubtracted = True
                    if "-" in axioms_column.split(":")[0] or "+" in axioms_column.split(":")[0]:
                        if "-" in axioms_column.split(":")[0]:
                            axioms_column = axioms_column.split("-")[1]
                            isSubtracted = False
                        else:
                            axioms_column = axioms_column.split("+")[1]

                    pitfall = URIRef(f"{prefixes['base']}{code_column}")
                    # add pitfall 
                    graph.add((pitfall, RDF.type, PITFALL))

                    pitfall_presence = URIRef(f"{prefixes["base"]}{uuid4()}")
                    # add pitfall presence
                    graph.add((pitfall_presence, RDF.type, GENERATEDPITFALLPRESENCE))

                    # link pitfall presence to scan
                    graph.add((scan, INCLUDES, pitfall_presence))

                    # add link to pitfall 
                    graph.add((pitfall_presence, CONCERNS, pitfall))

                    # add link to interaction 
                    graph.add((pitfall_presence, WASGENERATEDBY, interaction_generation))

                    # add correction
                    correction = URIRef(f"{prefixes["base"]}{uuid4()}")
                    graph.add((correction, RDF.type, POSITIVECORRECTION if correction_column == "+" else NEGATIVECORRECTION))
                    graph.add((correction, TERMS_SUBJECT, pitfall_presence))
                    graph.add((correction, EVALUATEDBY, OOPS))
                    graph.add((correction, WASGENERATEDBY, interaction_correction))
                    
                    for axiom in axioms_column.split("."):
                        print(axiom)
                        if axiom.strip() == "":
                            continue  # Skip empty axioms
                        axiom = axiom.lstrip(" ")
                        elements = axiom.split(" ")
                        subject_value = elements[0].strip()
                        predicate_value = elements[1].strip()
                        object_value = " ".join(elements[2:])

                        print(f"Adding triple {subject_value} - {predicate_value} - {object_value}")


                        statement = URIRef(f"{prefixes["rdf"]}{uuid4()}")
                        # add statement
                        graph.add((statement, RDF.type, STATEMENT))

                        # add subject to statement
                        subject = URIRef(f"{prefixes["base"]}{uuid4()}")
                        graph.add((subject, NAME, Literal(subject_value)))
                        graph.add((statement, SUBJECT, subject))

                        # add predicate to statement
                        predicate = URIRef(f"{prefixes["base"]}{uuid4()}")
                        graph.add((predicate, NAME, Literal(predicate_value)))
                        graph.add((statement, PREDICATE, predicate))
                        
                        # add object to statement
                        object = URIRef(f"{prefixes["base"]}{uuid4()}")
                        graph.add((object, NAME, Literal(object_value)))
                        graph.add((statement, OBJECT, object))

                        # add toSubtract to statement
                        graph.add((statement, ISSUBTRACTED, Literal(isSubtracted)))

                        # link subject, predicate, object to ontology
                        graph.add((subject, ISPARTOF, ontology))
                        graph.add((predicate, ISPARTOF, ontology))
                        graph.add((object, ISPARTOF, ontology))

                        graph.add((correction, INCLUDES, statement))
    return graph


if __name__ == "__main__":
    goops_path = "g-oops filled.rdf"
    filled_goops_path = "g-oops filled.rdf"
    graph = load_ontology(Path(goops_path))
    ontologies = ["agento", "ceon", "dul", "eventour", "ishikawa-diagram-ontology", "k-hub", "miao", "modsci", "onto-harms", "ontopfas", "ontopret", "pizza", "pko", "polo", "rml-core", "rtskg", "ship", "vibe", "wear4pdmove", "wine"]
    models = ["flinth", "gemma", "gpt", "nvidia", "qwen"]
    #ontologies = ["wear4pdmove"]
    #models = ["gemma"]
    filled_graph = fill_injected_goops(graph, ontologies, models)
    filled_graph.serialize(destination=filled_goops_path, format="xml")