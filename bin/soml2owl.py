import yaml
import argparse
from rdflib import Graph, Namespace, RDF, RDFS, OWL, XSD, Literal, BNode

def collection_from_list(g, *rest):
    node_union = BNode()
    g.add((node_union, RDF.first, rest[0]))
    if len(rest) > 1:
        g.add((node_union, RDF.rest, collection_from_list(g, *(rest[1:]))))
    else:
        g.add((node_union, RDF.rest, RDF.nil))
    return node_union

def load_soml_schema(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        return yaml.safe_load(file)

def initialize_graph(base):
    g = Graph()
    base_ont = Namespace(base)
    schema = Namespace("https://schema.org/")
    g.bind("base_ont", base_ont)
    g.bind("schema", schema)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    g.bind("xsd", XSD)
    return g, base_ont, schema

def merge_object_property_ranges(graph):
    updated_graph = Graph()
    updated_graph += graph

    properties_to_update = {}
    for s, _, _ in graph.triples((None, RDF.type, OWL.ObjectProperty)):
        ranges = list(graph.objects(s, RDFS.range))
        if len(ranges) > 1:
            properties_to_update[s] = ranges

    for prop, ranges in properties_to_update.items():
        for r in ranges:
            updated_graph.remove((prop, RDFS.range, r))

        union_bnode = BNode()
        restriction_bnode = BNode()
        updated_graph.add((restriction_bnode, RDF.type, OWL.Restriction))
        updated_graph.add((restriction_bnode, OWL.onProperty, prop))
        updated_graph.add((restriction_bnode, OWL.unionOf, collection_from_list(updated_graph, *ranges)))
        updated_graph.add((prop, RDFS.range, restriction_bnode))

    return updated_graph

def get_rdf_type(soml_type, base_ont):
    xsd_mapping = {
        "string": XSD.string,
        "int": XSD.integer,
        "boolean": XSD.boolean,
        "decimal": XSD.decimal,
        "dateTime": XSD.dateTime,
        "iri": XSD.anyURI
    }
    if soml_type in xsd_mapping:
        return xsd_mapping[soml_type]
    return base_ont[soml_type] if soml_type[0].isupper() else XSD.string

def convert_types(g, base_ont, types):
    for type_name, type_data in types.items():
        type_uri = base_ont[type_name]
        g.add((type_uri, RDF.type, RDFS.Datatype))
        list_items = [Literal(v["name"]) for v in type_data["values"]]
        equivalent_class_bnode = BNode()
        g.add((type_uri, OWL.equivalentClass, equivalent_class_bnode))
        g.add((equivalent_class_bnode, RDF.type, RDFS.Datatype))
        g.add((equivalent_class_bnode, OWL.oneOf, collection_from_list(g, *list_items)))

def convert_objects(g, base_ont, schema, objects):
    for obj_name, obj_data in objects.items():
        obj_uri = base_ont[obj_name]
        g.add((obj_uri, RDF.type, OWL.Class))
        g.add((obj_uri, RDFS.comment, Literal(obj_data["label"])))
        for prop_name, prop_data in obj_data.get("props", {}).items():
            prop_uri = base_ont[prop_name]
            prop_range = get_rdf_type(prop_data.get("range", "string"), base_ont)
            is_object_property = isinstance(prop_range, (str, Namespace)) and str(prop_range).startswith(str(base_ont))
            prop_type = OWL.ObjectProperty if is_object_property else OWL.DatatypeProperty
            g.add((prop_uri, RDF.type, prop_type))
            g.add((prop_uri, RDFS.comment, Literal(prop_data["label"])))
            g.add((prop_uri, RDFS.range, prop_range))
            g.add((prop_uri, schema.domainIncludes, obj_uri))

            # Add owl:inverseOf if inverseAlias exists
            if "inverseAlias" in prop_data:
                inverse_prop_uri = base_ont[prop_data["inverseAlias"]]
                g.add((prop_uri, OWL.inverseOf, inverse_prop_uri))

        for prop_name, prop_data in obj_data.get("props", {}).items():
            restriction_bnode = BNode()
            g.add((restriction_bnode, RDF.type, OWL.Restriction))
            g.add((restriction_bnode, OWL.onProperty, base_ont[prop_name]))

            prop_range = get_rdf_type(prop_data.get("range", "string"), base_ont)
            if "min" in prop_data and prop_data["min"] >= 1:
                g.add((restriction_bnode, OWL.someValuesFrom, prop_range))
                g.add((restriction_bnode, OWL.minCardinality, Literal(prop_data["min"], datatype=XSD.integer)))
            if "max" in prop_data and prop_data["max"] != "inf":
                g.add((restriction_bnode, OWL.maxCardinality, Literal(prop_data["max"], datatype=XSD.integer)))
            else:
                g.add((restriction_bnode, OWL.allValuesFrom, prop_range))

            g.add((obj_uri, RDFS.subClassOf, restriction_bnode))

def convert_soml_to_turtle(soml_schema, base):
    g, base_ont, schema = initialize_graph(base)
    convert_types(g, base_ont, soml_schema["types"])
    convert_objects(g, base_ont, schema, soml_schema["objects"])
    g = merge_object_property_ranges(g)
    return g.serialize(format="turtle", base=base)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert SOML YAML schema to OWL Turtle ontology.")
    parser.add_argument("-i", "--input", required=True, help="Path to the input YAML file")
    parser.add_argument("-o", "--output", required=True, help="Path to the output TTL file")
    parser.add_argument("-b", "--base", required=True, help="Base URI for the ontology")
    args = parser.parse_args()

    soml_schema = load_soml_schema(args.input)
    turtle_output = convert_soml_to_turtle(soml_schema, args.base)

    with open(args.output, "w", encoding="utf-8") as f:
        f.write(turtle_output)

    print(f"Conversion complete. RDF Turtle saved to: {args.output}")
