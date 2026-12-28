"""Contrato da medição da issue #6: categorias separadas, sem rede."""
from tests.faithfulness_metrics import categorizar, itens_avaliaveis


def test_recusa_nao_e_infidelidade():
    assert categorizar("Não encontrei no documento.", None) == \
        "recusa_gerador"
    assert categorizar("Não encontrei.", {"sustentada": False}) == \
        "recusa_gerador"


def test_ilegivel_nao_conta_como_sustentada():
    assert categorizar("Resposta qualquer.", None) == "veredito_ilegivel"
    assert categorizar("Resposta.", {"bruto": "talvez"}) == \
        "veredito_ilegivel"


def test_sustentada_e_nao_sustentada():
    assert categorizar("Resposta.", {"sustentada": True}) == "sustentada"
    assert categorizar("Resposta.", {"sustentada": False}) == \
        "nao_sustentada"


def test_amostra_exclui_admin_e_sem_chunk_esperado():
    golden = [
        {"id": "gs01", "papel": "viewer", "chunks_fonte_esperados": ["a"]},
        {"id": "gs51", "papel": "viewer", "chunks_fonte_esperados": ["a"]},
        {"id": "gs41", "papel": "viewer", "chunks_fonte_esperados": []},
        {"id": "gs60", "papel": "admin", "chunks_fonte_esperados": ["a"]},
    ]
    assert [i["id"] for i in itens_avaliaveis(golden)] == ["gs01"]
