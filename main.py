import spacy, networkx as nx, re, sys, fitz
from pathlib import Path
from itertools import combinations
from collections import defaultdict
from sklearn.feature_extraction.text import TfidfVectorizer
from graphviz import Digraph

# --- CONSTANTES ---
SPACY_MODEL_PT = "pt_core_news_lg"
DATA_FOLDER = Path('data')
OUTPUT_FOLDER = Path("output")
PNG_FILE = OUTPUT_FOLDER / "mapa_conceitual"
STOP_NOUNS = {"coisa","pessoa","algo","alguém","ele","ela","eles","elas","isso","exemplo","artigo","que","caso","uso","vez","parte","tipo","forma","valor","capítulo","seção","página","figura","tabela","autor","apêndice","ano","dia","mundo","trabalho","nível","área","campo","fato","problema","sistema","modelo","conceito","termo","quadro","gráfico","imagem"}
FINAL_MAP_NODE_COUNT = 20
FINAL_MAP_EDGE_COUNT = 40

def main():
    print("---- Initiating the creation of the conceptual map -----")

    try:
        model_pln = spacy.load(SPACY_MODEL_PT)
    except OSError:
        sys.exit(1)

    raw_text = pipeline_1_colect_texts(DATA_FOLDER)
    clean_text = pipeline_2_clean_texts(raw_text)
    concepts = pipeline_3_extract_concepts(clean_text, model_pln)
    relevancy = pipeline_4_vectorize(concepts)
    pipeline_5_generate_map(concepts, relevancy)
    print("Complete!")

def pipeline_1_colect_texts(pasta: Path) -> str:
    texts = []
    print(f"Reading files of {pasta}")

    for pdf_file in pasta.glob("*.pdf"):
        try:
            texts.append("\n".join(pagina.get_text() for pagina in fitz.open(pdf_file)))
        except Exception as error:
            print(f"Error reading {pdf_file}")
    
    return "\n\n".join(texts)

def pipeline_2_clean_texts(text: str) -> str:
    print("Cleaning text...")
    clean = re.sub(r'(\w+)-\n(\w+)', r'\1\2', text)
    clean = re.sub(r'\n+', ' ', clean)
    clean = re.sub(r'([.!?])(\w)', r'\1 \2', clean)
    clean = re.sub(r'[^a-zA-Z0-9\s.,áéíóúâêîôûàçãõüÁÉÍÓÚÂÊÎÔÛÀÇÃÕÜ-]', '', clean)
    return re.sub(r'\s+', ' ', clean).strip()

def pipeline_3_extract_concepts(text: str, model_pln) -> list[list[str]]:
    model_pln.max_length = len(text) * 1.1
    document = model_pln(text)
    concepts = []

    for phrase in document.sents:
        if len(phrase.text) <= 20:
            continue

        phrase_concepts = []
        for token in phrase:
            if token.pos_ in {"NOUN", "PROPN", "VERB"}:
                lemma = token.lemma_.lower()
                if lemma not in STOP_NOUNS and len(lemma) > 2:
                    phrase_concepts.append(lemma)

        if len(phrase_concepts) >= 2:
            concepts.append(list(set(phrase_concepts)))

    print(f"{len(concepts)} relevant concepts")
    return concepts


def pipeline_4_vectorize(concepts: list[list[str]]) -> dict[str, float]:
    if not concepts:
        return {}
    
    print("Vectorizing with TF-IDF")

    corpus = [" ".join(c) for c in concepts]
    vectorizer = TfidfVectorizer(max_features=2000)
    matrix_tfidf = vectorizer.fit_transform(corpus)
    return dict(zip(vectorizer.get_feature_names_out(), matrix_tfidf.sum(axis=0).A1))

def pipeline_5_generate_map(concepts, relevancy):
    if not concepts or not relevancy:
        return print("Not enough data")
    
    print("Creating map!")
    graph = construct_graph(concepts, relevancy)
    graph = refine_graph(graph, relevancy, FINAL_MAP_NODE_COUNT, FINAL_MAP_EDGE_COUNT)
    OUTPUT_FOLDER.mkdir(exist_ok=True)
    _save_map(graph, PNG_FILE)
    print("Graph created!")

def construct_graph(concepts, relevancy):
    graph, edge_weights, count_nodes = nx.Graph(), defaultdict(int), defaultdict(int)
    
    for phase_concepts in concepts:
        # FIX: iterate over the inner list, not over the entire concepts list
        for concept in phase_concepts:
            count_nodes[concept] += 1
        
        # Create edges between all pairs of concepts in the same sentence
        for concept_a, concept_b in combinations(phase_concepts, 2):
            edge = tuple(sorted((concept_a, concept_b)))
            edge_weights[edge] += 1

    # Add nodes to the graph
    for node, count in count_nodes.items():
        graph.add_node(node, size=10 + relevancy.get(node, 0) * 100, label=node)

    # Add edges to the graph
    for (origin_node, destiny_node), weight in edge_weights.items():
        graph.add_edge(origin_node, destiny_node, weight=weight)

    return graph

    
def refine_graph(graph, relevancy, max_nodes, max_edges):
    if not graph.nodes:
        return graph
    
    # Select the most relevant nodes
    top_nodes = sorted(graph.nodes, key=lambda n: relevancy.get(n, 0), reverse=True)[:max_nodes]
    sub_graph = graph.subgraph(top_nodes).copy()
    
    # Limit edges to the most weighted ones
    if sub_graph.number_of_edges() > max_edges:
        ordened_edges = sorted(sub_graph.edges(data=True), key=lambda x: x[2]['weight'], reverse=True)
        sub_graph.remove_edges_from([(origin, destiny) for origin, destiny, _ in ordened_edges[max_edges:]])
    
    # Remove isolated nodes (degree == 0)
    sub_graph.remove_nodes_from([node for node in sub_graph if sub_graph.degree(node) == 0])
    
    return sub_graph
                               
def _save_map(graph, path: Path):
    diagram = Digraph(comment="Mapa Conceitual NLP+DM", format="png")
    diagram.attr(rankdir="LR", bgcolor="white", nodesep="0.8", ranksep="1.0")
    for node, attributes in graph.nodes(data=True):
        diagram.node(
            node,
            label=attributes.get("label", node),
            style="rounded,filled",
            fillcolor="#4C8BF5",
            shape="box",
            fontsize=str(12 + max(0.5, min(2.0, attributes.get('size', 10) / 30)) * 2),
        )
    for origin, destiny, attributes in graph.edges(data=True):
        diagram.edge(origin, destiny, color="#666666", penwidth=str(0.5 + attributes.get("weight", 1) * 0.1))
    try:
        diagram.render(path.stem, directory=str(path.parent), view=False)
    except Exception as erro:
        print("Erro Graphviz:", erro)
main()