# G-OOPS

| Prefix | IRI |
|----------|----------|
| g-oops: | https://www.lirmm.fr/g-oops (to appear)  |

## Scope 
<p style="text-align: justify;">
G-OOPS is a knowledge graph for OOPS! analysis. This resource has been constructed by native and generated pitfalls on existing ontologies. Its primary use is to improve Large Language Models in proposing correct suggestions for solving pitfalls. Its evaluation is based on the OOPS! tool. 
</p>

<p align="center">
  <img src="ontology/schemas/schema.png" width="1000">
</p>

## Evaluation

A static [evaluation](https://github.com/davide1797/ExoRA/tree/main/evaluations) has been assessed by evaluating the following aspects:
- [answers](https://github.com/davide1797/G-OOPS/blob/main/evaluations/CQs.csv) to the competency questions,
- the correct information distribution measured by [OntoMetrics](https://github.com/davide1797/ExoRA/blob/main/evaluations/ontometrics.csv),
- the avoidance of conceptual pitfalls measured by [OOPS](https://github.com/davide1797/ExoRA/blob/main/evaluations/OOPS!.pdf),
- the respect for the FAIR principles measured by [FOOPS](https://github.com/davide1797/ExoRA/blob/main/evaluations/FOOPS.pdf).

## Content

The repository comprises the following resources:
- functional requirements expressed as [competency questions](https://github.com/davide1797/ExoRA/blob/main/evaluations/CQs.csv),
- [schema](https://github.com/davide1797/G-OOPS/blob/main/ontology/g-oops_ontology.png) of the ontology expressed with [Diagrams.net](https://www.drawio.com/),
- [source](https://github.com/davide1797/ExoRA/blob/main/ontology/) of the ontology schema (available in RDF and TTL),
- [source](https://github.com/davide1797/ExoRA/blob/main/ontology/) of the whole KG (available in RDF and TTL),
- [evaluation](https://github.com/davide1797/ExoRA/blob/main/evaluations/) results,
- [documentation](https://davide1797.github.io/ExoRA/) of the resource.
- [src]() used in the experiments for G-OOPS creation and evaluation for pitfall correction.

## Publications
- Davide Di Pierro, Lylia Abrouk, Danaï Symeonidou: _G-OOPS: A Knowledge Graph for Improving LLMs in Correcting OOPS! Pitfalls._ European Semantic Web Conference 2027 (submitted).

## Authored by:
Davide Di Pierro davide.di-pierro@lirmm.fr <br/>
Lylia Abrouk lylia.abrouk@lirmm.fr <br/>
Danaï Symeonidou danai.symeonidou@inrae.fr 
