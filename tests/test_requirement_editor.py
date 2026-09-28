"""Browser behavior of the progressively enhanced editor (no provider mock)."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright
from test_workflows import app, register, sign_in


def test_requirement_rows_preserve_contract_and_fallback(app):
    c=app.test_client(); register(c,'editor@example.test','recruiter'); sign_in(c,'editor@example.test')
    html=c.get('/jobs/new').get_data(as_text=True)
    script=(Path(__file__).parents[1]/'recruitai/static/app.js').read_text(encoding='utf-8')
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(); page.set_content(html); page.add_script_tag(content=script)
        assert page.get_by_role('button',name='Thêm yêu cầu',exact=True).count()==1
        page.get_by_role('button',name='Thêm yêu cầu',exact=True).click()
        row=page.locator('[data-requirement-row]')
        row.get_by_label('Nội dung yêu cầu').fill('Python <script>safe</script>')
        row.get_by_label('Loại yêu cầu').select_option('preferred')
        row.get_by_label('Trọng số').fill('35.5')
        page.add_style_tag(path=str(Path(__file__).parents[1]/'recruitai/static/app.css'))
        assert row.get_by_label('Áp dụng').evaluate('(el)=>getComputedStyle(el.parentElement).display')=='flex'
        row.get_by_label('Áp dụng').uncheck()
        items=json.loads(page.locator('[name=requirements_json]').input_value())
        assert items[0]['text']=='Python <script>safe</script>'
        assert items[0]['kind']=='preferred' and items[0]['weight']==35.5 and items[0]['applicable'] is False
        rid=items[0]['id']
        page.get_by_role('button',name='Thêm yêu cầu',exact=True).click()
        page.locator('[data-requirement-row]').last.get_by_label('Nội dung yêu cầu').fill('SQL')
        assert json.loads(page.locator('[name=requirements_json]').input_value())[0]['id']==rid
        row.first.get_by_role('button',name='Xóa yêu cầu').click()
        assert len(json.loads(page.locator('[name=requirements_json]').input_value()))==1
        page.locator('[data-requirement-row]').get_by_role('button',name='Xóa yêu cầu').click()
        assert page.locator('[name=requirements_json]').input_value()=='[]'
        page.set_content(html.replace('>[]</textarea>', '>{invalid</textarea>')); page.add_script_tag(content=script)
        assert page.locator('[name=requirements_json]').is_visible()
        browser.close()
