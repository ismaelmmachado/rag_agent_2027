import json
import sys

def validate():
    with open("data/golden_set.json") as f:
        gs = json.load(f)
    
    ids = set()
    for i, item in enumerate(gs):
        # Validador: schema completo
        for req in ["id", "pergunta", "resposta_esperada", "chunks_fonte_esperados", "papel", "dificuldade"]:
            if req not in item:
                print(f"Erro: Item {i} ({item.get('id', 'sem id')}) faltando {req}")
                sys.exit(1)
        
        # Validador: ids únicos
        if item["id"] in ids:
            print(f"Erro: ID duplicado {item['id']}")
            sys.exit(1)
        ids.add(item["id"])
        
        # Validador: placeholder reprova
        if "TODO" in item["pergunta"] or "TODO" in item["resposta_esperada"]:
            print(f"Erro: Item {item['id']} tem placeholder")
            sys.exit(1)
    
    print("Golden set válido: schema, ids únicos, sem placeholders.")

if __name__ == "__main__":
    validate()
