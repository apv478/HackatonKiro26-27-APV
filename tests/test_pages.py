import pytest


@pytest.mark.parametrize("url", ["/", "/aviso-legal", "/privacidad", "/accesibilidad"])
def test_page_is_accessible_shell(client, url):
    response = client.get(url)
    html = response.get_data(as_text=True)
    assert response.status_code == 200
    assert '<html lang="es">' in html
    assert html.count("<h1") == 1
    assert 'href="#contenido"' in html
    # R7.1: enlaces legales en todas las páginas
    assert 'href="/aviso-legal"' in html and 'href="/privacidad"' in html
    # Demo identificada
    assert "datos son ficticios" in html


def test_brand_assets_exist(client):
    for name in ("umbral-simbolo.svg", "umbral-simbolo-mono.svg", "umbral-horizontal.svg",
                 "umbral-horizontal-oscuro.svg", "umbral-horizontal-mono.svg", "favicon.svg"):
        assert client.get(f"/static/brand/{name}").status_code == 200
