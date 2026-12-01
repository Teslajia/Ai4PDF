from playwright.sync_api import expect

from test_browser import browser, services


def test_existing_translations_repair_scripts_and_unicode_without_rewriting_prose(browser,services):
    base,_,_=services
    page=browser.new_page(viewport={'width':1100,'height':900});page.goto(base)
    result=page.evaluate(r'''async()=>{
      const {renderTranslationMath,formatTranslationMath}=await import('/static/translation-math.js');
      const node=document.createElement('div');node.id='math-test';node.className='translated-text';document.body.append(node);
      const formulas=[{plain:'m2',tex:'m^{2}'},{plain:'Gb',tex:'G_{b}'},{plain:'▽h',tex:'\\triangledown_{h}'},{plain:'▽w',tex:'\\triangledown_{w}'},{plain:'▽c',tex:'\\triangledown_{c}'}];
      const text='对于尺寸为 m2 的 CFA，使用 Gb。\\(h(c) \\in \\{0,1,\\ldots,m2\\}\\)，\\(|h|=m2\\)。其中，\\(\\▽h\\)、\\(\\▽w\\) 和 \\(\\▽c\\) 是梯度。';
      renderTranslationMath(node,text,formulas);
      return {formatted:formatTranslationMath(text,formulas),tex:[...node.querySelectorAll('annotation')].map(n=>n.textContent)};
    }''')
    assert result['tex']==['m^{2}','G_{b}',r'h(c) \in \{0,1,\ldots,m^{2}\}',r'|h|=m^{2}',r'\triangledown_{h}',r'\triangledown_{w}',r'\triangledown_{c}']
    expect(page.locator('#math-test .katex')).to_have_count(7)
    expect(page.locator('#math-test .katex-error,#math-test .math-fallback')).to_have_count(0)
    extra=page.evaluate(r'''async()=>{
      const {renderTranslationMath,formatTranslationMath}=await import('/static/translation-math.js');
      const text='m2, xm2, m20, $5 and $10, `m2 \\(x_i\\)`, \\(\\nabla_h\\), \\(\\∇_w\\), \\(\\frac{1}\\), \\(z^2\\), <img src=x onerror="window.badMath=true">';
      const node=document.querySelector('#math-test');renderTranslationMath(node,text);
      return {text:node.textContent,tex:[...node.querySelectorAll('annotation')].map(n=>n.textContent),formatted:formatTranslationMath(text,[{plain:'m2',tex:'m^{2}'}])};
    }''')
    assert extra['text'].startswith('m2, xm2, m20, $5 and $10, `m2')
    assert extra['tex']==[r'\nabla_h',r'\nabla _w','z^2']
    assert extra['formatted'].startswith(r'\(m^{2}\), xm2, m20')
    expect(page.locator('#math-test .math-fallback')).to_have_count(1)
    expect(page.locator('#math-test img')).to_have_count(0)
    assert page.evaluate('window.badMath') is None
    page.close()
