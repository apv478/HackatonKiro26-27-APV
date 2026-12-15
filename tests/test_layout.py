"""Regresiones de la revisión visual de release (alineación e impresión)."""


def css(client):
    return client.get("/static/css/umbral.css").get_data(as_text=True)


def test_hint_is_rendered_after_the_input_so_rows_align(client):
    html = client.get("/entidad").get_data(as_text=True)
    assert html.index('id="f-nif"') < html.index('id="h-nif"')
    assert 'aria-describedby="h-nif"' in html


def test_fact_lists_inside_forms_are_not_spaced_per_item(client):
    assert ".form.facts > * + * { margin-top: 0; }" in css(client)


def test_table_headers_and_nif_do_not_break_mid_word(client):
    styles = css(client)
    assert "th, .mono, td.num { overflow-wrap: normal; }" in styles
    assert ".mono { white-space: nowrap; }" in styles
    html = client.get("/fiscal/modelo-182").get_data(as_text=True)
    assert "Prov.</th>" not in html and "Natur.</th>" not in html


def test_print_rules_keep_rows_and_closing_together(client):
    styles = css(client)
    print_block = styles[styles.index("@media print"):]
    assert ".cert-table tr, .certificate ol li, .cert-sign, .cert-demo, .cert-head { break-inside: avoid; }" in print_block
    assert ".cert-table thead { display: table-header-group; }" in print_block
    assert ".cert-summary, .cert-end { break-inside: avoid; }" in print_block
    assert 'counter(page) " de " counter(pages)' in print_block


def test_certificate_marks_summary_and_closing_blocks(client):
    from test_certificates import issue, make_donation

    donation_id = make_donation(client)
    issue(client, donation_id)
    html = client.get(f"/donaciones/{donation_id}/certificado").get_data(as_text=True)
    assert 'class="cert-table cert-summary"' in html and 'class="cert-end"' in html
