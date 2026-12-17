# Changelog

## 2026-12-17 owl2soml: cardinality from OWL restrictions

- Fix https://github.com/VladimirAlexiev/soml/issues/1
- Set class-level prop `min, max` from OWL restrictions in `rdfs:subClassOf` or `owl:equivalentClass` (also inside `owl:intersectionOf`):
  `owl:cardinality` sets `min` and `max`, `owl:minCardinality` sets `min`, `owl:maxCardinality` sets `max`, `owl:someValuesFrom` sets `min: 1`
- The qualified variants always set `min`, but set `max` only if `owl:onClass` counts all values of the prop (it's `owl:Thing`, `rdfs:Resource`, `rdfs:Literal`, or the only `rdfs:range` of the prop)
- When several factors set cardinality (`owl:FunctionalProperty`, `cims:multiplicity`, restrictions, the "name" characteristic), take the largest `min` and the smallest `max`. If `min>max`, stop with an error. Before, `owl:FunctionalProperty` was ignored if the prop had `cims:multiplicity`
- Emit class-level `min, max` only if they differ from the global prop
- A restriction adds the prop to the class. A restriction on a prop that is not declared gives a warning (eg FIBO restrictions on LCC props, when the LCC ontologies are not loaded)
- Errors exit with code 1 (before 0), so `make` stops
- See [owl2soml/README: Cardinality](owl2soml/README.md#cardinality)
- In the examples, only these outputs change: `fibo-FND` (343 `min` and 64 `max` in classes, 48 warnings about LCC props) and `gvp` (`skosxl:literalForm` is `min: 1, max: 1` in `skosxl:Label`)

## 2026-12-17 owl2soml: `AtteanX::Store::Memory2`

- Fix https://github.com/VladimirAlexiev/soml/issues/10 (see also [attean#154](https://github.com/kasei/attean/issues/154))
- Store quads in `AtteanX::Store::Memory2` (Attean 0.042) instead of `AtteanX::Store::Memory`. The output is the same, and the tool is 5x to 40x faster:
  `schema.ttl` takes 10s (was 3m39s), `fibo-FND.ttl` 8s (was 5m27s), `gvp.ttl` 6s (was 1m10s), DBpedia `dbo.ttl` 28s.
  On the same machine, the store change alone takes `schema.ttl` from 52s to 10s.
  See [owl2soml/eg/README: Performance](owl2soml/eg/README.md#performance)
- The env var `OWL2SOML_STORE` selects another Attean store: `Memory` (old, slow), `Memory2` (default) or `DBI` (temporary SQLite store, needs `AtteanX::Store::DBI`)
- Install `Attean` 0.042 or later, which is the first release that ships Memory2
- Regenerate all examples in `owl2soml/eg` (`*.yaml`, `*.log`), including the new `dbo-super.yaml`. Update the timings in `owl2soml/eg/README.md`
- `schema.yaml` and `schema-all-layers.yaml` now have a `URL` object with prop `category`. This is not caused by the store: `schema.ttl` still lists `schema:URL` as domain of `schema:category` ([schemaorg#2536](https://github.com/schemaorg/schemaorg/issues/2536)) and the tool only warns about it
- `fibo-FND` has many ontologies, and the one whose metadata is used depends on the store order: it is now `FND/Accounting/AccountingEquity`

## 2025-02-18 owl2soml: DBpedia Ontology

- Tested it on another big ontology, see [DBpedia Ontology](owl2soml/eg/README.md#dbpedia-ontology)
- Downgrade `dbd:` datatypes (`<http://dbpedia.org/datatype/>`) to `decimal` or `string`
- Produced `dbo.yaml` (SOML schema) and `dbo-simplified.yaml` (simplified schema for LLM querying) with `bin/soml-simplify.pl`

## 2020-11-13 owl2soml: lowercase prop names

- Lowercase the first letter of prop names

## 2020-11-10 owl2soml: CIM additions

- See [CIM-additions.md](owl2soml/CIM-additions.md)

## 2020-08-21 owl2soml: `rdf:PlainLiteral`, `xsd:float`

- Map `rdf:PlainLiteral` same as `rdfs:Literal` (to `string`, `langString` or `stringOrLangString` depending on `-string` option)
- Map `xsd:float` to `xsd:double` (previously it was downgraded to string)

## 2020-06-30 owl2soml: `-lang`

- Add option `-lang`, see [Lang Specs](owl2soml/README.md#lang-specs)

## 2020-06-16 owl2soml: `-super`, `-name`, `-string`

- Add option `-super`, see [Superclass Interfaces](owl2soml/README.md#superclass-interfaces)
- Add option `-name`, see [Name Characteristic](owl2soml/README.md#name-characteristic)
- Add option `-string`, see [String Handling](owl2soml/README.md#string-handling): emit `stringOrLangString` vs `langString` vs `string`
- Add test versions `*.yaml` (without superclass interfaces) vs `*-super.yaml` (with superclass interfaces)

## 2020-05-04 owl2soml: `-voc NONE`

- Document Java version extensions
- Option `-voc NONE`, so that `-id` and `-label` can be used independently

## 2020-04-15 owl2soml: `schema:URL` as domain

- `schema:URL` is domain of `schema:category` ([schemaorg#2536](https://github.com/schemaorg/schemaorg/issues/2536)), but is in `%DATATYPES` so filter it out

## 2020-04-14 owl2soml: `-label`

- If `-id` then don't look for any ontology metadata
- Add option `-label` to specify SOML label
- Always emit RDF terms for objects and props (don't use defaults) for clarity
- Domains "fix for referenced classes": emit "type" at concrete superclass, not at abstract
- Add description to interfaces: `XInterface: {descr: "Abstract superclass of X"}`
- `schema:Float` is a subclass of `DataType` (not a datatype directly), but is in `%DATATYPES` map, so don't emit as class

## 2020-04-10 owl2soml: `-id`

- Fix regression in `@classes`: emitted props also as classes
- Add option `-id` to set only the SOML id and not `vocab_prefix`
- Sort labels before taking the first one, and descriptions before concatenating them

## 2020-04-09 owl2soml: lift `inherits` to abstract superclasses

- Rewrite of `make_superClass, fix_superClasses` to `make_inherits, make_super, lift_super`:
  lift `inherits` relation to abstract superclasses, if any
- Sort `creator` in order to be deterministic
- Print out all classes in warnings "Multiple superclasses/ranges found"
- List ignored classes in `@NO_CLASSES` and print them in `usage()`

## 2020-04-06 owl2soml: undefined classes, unsupported datatypes

- `make_superClass()`: fix `ERROR: Object 'lcclr:Arrangement' should have at least one type value`:
  declare RDF `type` of undefined (external) classes
- Emit the RDF `type` of superclasses at the concrete class not the abstract Interface
- Filter out unsupported datatypes (using a blacklist `@NO_DATATYPES`) and issue warning
- Sort multiple superclasses and multiple ranges by SOML name before picking the first one, in order to be deterministic
- Don't mangle prefixed names: PLATFORM-1625 "Allow punctuation in local names and prefixes" replaces `[-_.:]` with `_` so we don't need to do it

## 2020-04-05 owl2soml: more datatypes; `eg/Makefile`

- Add datatypes `xsd:dateTimeStamp` (mapped to `dateTime`), `fibo-fnd-dt-fd:CombinedDateTime` (mapped to `dateOrYearOrMonth`), `owl:rational` (mapped to `xsd:decimal` even though that's a lie)
- Add `owl2soml/eg/Makefile` to make the various examples; capture stderr warnings in `.log`

## 2020-04-03 owl2soml: IRI datatypes; deterministic descriptions

- `make_superClass()`: fix to return both values when cached: `Use of uninitialized value $super2 in concatenation (.) or string at owl2soml.pl line 420.`
- `schema:URL, rdfs:Resource, xsd:anyURI` are mapped to `iri`, i.e. a "free-standing" IRI pointing to an external resource (before only the first one was)
- `get_descr()`: Sort multiple descriptions before concatenating, so the output is deterministic

## 2020-03-15 owl2soml: inverses

- Emit `owl:inverseOf` in both directions

## 2020-03-13 owl2soml: more prop types

- Recognize extra prop types: `owl:FunctionalProperty owl:InverseFunctionalProperty owl:ReflexiveProperty owl:IrreflexiveProperty owl:SymmetricProperty owl:AsymmetricProperty owl:TransitiveProperty`
- Ignore `owl:topObjectProperty owl:bottomObjectProperty owl:topDataProperty owl:bottomDataProperty`

## 2020-03-12 owl2soml: abstract superclasses

- Ignore `owl:Thing owl:Nothing` as classes, in particular in `rdfs:subClassOf`
- Use `*Interface` instead of `*Common` for abstract super-classes
- `fix_superClasses`: Migrate props from concrete subclass to its corresponding abstract superclass
- Handle `vann:preferredNamespacePrefix`
- Unicode: `Wide character in print at owl2soml.pl line 445`: fixed by `use open ':std', ':encoding(utf8)'`

## 2020-02-27 owl2soml: initial version

- Initial version
