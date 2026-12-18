# Inject pitfalls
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


# Pitfall Solving without G-OOPS
You are an expert in OWL ontology engineering.

Your task is to solve the missing pitfalls listed below
into the provided ontology.

ONTOLOGY:
{ontology_content}

PITFALLS:
{pitfalls_content}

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



# Pitfall Solving with G-OOPS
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
