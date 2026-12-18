const key='paperdesk.fontSizes';

export function initAppearance(reading){
  const controls=[...document.querySelectorAll('.font-controls input')];
  const error=document.querySelector('#font-error');
  const sizes={};
  function apply(input,value){
    const area=input.id.slice('font-'.length);
    // The native range enforces the step and the limits of each area.
    input.value=Number.isFinite(value)?value:100;
    sizes[area]=input.valueAsNumber;
    document.documentElement.style.setProperty('--font-'+area,String(sizes[area]/100));
    input.nextElementSibling.value=input.value+'%';
    input.setAttribute('aria-valuetext',input.value+'%');
  }
  function change(inputs,reset=false){
    const anchor=reading.capture();
    const chat=document.querySelector('#messages');
    const atEnd=chat.scrollHeight-chat.scrollTop-chat.clientHeight<3;
    for(const input of inputs)apply(input,reset?100:input.valueAsNumber);
    if(anchor)reading.restore(anchor,{exact:true});
    if(atEnd)chat.scrollTo({top:chat.scrollHeight,behavior:'instant'});
    try{
      localStorage.setItem(key,JSON.stringify(sizes));
      error.hidden=true;
    }catch{
      error.textContent='设置未保存：浏览器存储不可用，请检查后重试。';
      error.hidden=false;
    }
  }
  let saved;
  try{saved=JSON.parse(localStorage.getItem(key));}catch{}
  for(const input of controls){
    apply(input,saved?.[input.id.slice('font-'.length)]);
    input.oninput=()=>change([input]);
  }
  document.querySelector('#font-reset').onclick=()=>change(controls,true);
}
