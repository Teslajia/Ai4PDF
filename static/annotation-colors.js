const presets=new Map([
  ['#f4ca64','黄色'],['#79cbb5','绿色'],['#9db9ed','蓝色'],['#edacb8','粉色']
]);
const storageKey='paperdesk.annotationColors';
const valid=color=>typeof color==='string' && /^#[0-9a-f]{6}$/i.test(color);

function customColors(){
  try{
    const saved=JSON.parse(localStorage.getItem(storageKey));
    if(Array.isArray(saved))return saved.filter(valid).map(color=>color.toLowerCase());
  }catch{}
  return [];
}

// A popover is in the top layer, including when the draggable note editor
// is near an edge. Bound its scrolling area to the space above or below.
function position(menu,trigger){
  const rect=trigger.getBoundingClientRect(),gap=6;
  const above=rect.top-2*gap,below=innerHeight-rect.bottom-2*gap;
  const up=below<menu.scrollHeight+2 && above>below;
  menu.style.maxHeight=Math.min(320,Math.max(60,up?above:below))+'px';
  menu.style.top=(up?rect.top-gap-menu.offsetHeight:rect.bottom+gap)+'px';
  const left=trigger.id==='note-color'?rect.left:rect.right-menu.offsetWidth;
  menu.style.left=Math.max(gap,Math.min(left,innerWidth-menu.offsetWidth-gap))+'px';
}

export function annotationColors(notify){
  const toolbar=document.querySelector('#selection-toolbar');
  const selection=document.querySelector('#annotation-color'),note=document.querySelector('#note-color');
  const dialog=document.querySelector('#custom-color-dialog');
  const picker=document.querySelector('#custom-color'),hex=document.querySelector('#custom-color-hex');
  const custom=new Set();
  let addingTo;

  function choose(trigger,color){
    trigger.value=valid(color)?color.toLowerCase():'#f4ca64';
    trigger.style.setProperty('--swatch',trigger.value);
    trigger.title=trigger.value.toUpperCase();
    if(trigger===note)document.querySelector('#note-quote').style.setProperty('--swatch',trigger.value);
  }
  function populate(menu,trigger){
    for(const color of customColors())if(!presets.has(color))custom.add(color);
    const list=document.createElement('div');list.className='color-choices';
    // An existing annotation may come from a different browser's palette.
    for(const color of new Set([...presets.keys(),...custom,trigger.value])){
      const option=document.createElement('button');
      option.type='button';option.className='color-option';option.value=color;
      option.style.setProperty('--swatch',color);
      option.textContent=presets.get(color)||color.toUpperCase();
      option.title=color.toUpperCase();
      option.setAttribute('aria-pressed',String(color===trigger.value));
      option.onclick=()=>{choose(trigger,color);menu.hidePopover();};
      list.append(option);
    }
    const add=document.createElement('button');
    add.type='button';add.className='color-add';add.textContent='添加自定义颜色';
    add.onclick=()=>{
      menu.hidePopover();addingTo=trigger;
      picker.value=trigger.value;hex.value=trigger.value.toUpperCase();
      dialog.showModal();hex.select();
    };
    menu.replaceChildren(list,add);
  }
  for(const trigger of [selection,note]){
    const menu=document.getElementById(trigger.getAttribute('popovertarget'));
    choose(trigger,'#f4ca64');
    menu.onbeforetoggle=event=>{
      if(event.newState==='open'){
        populate(menu,trigger);
        requestAnimationFrame(()=>{
          if(!menu.matches(':popover-open'))return;
          position(menu,trigger);
          const active=menu.querySelector('[aria-pressed=true]');
          active.scrollIntoView({block:'nearest'});
        });
      }
    };
    // Don't collapse the document's native selection when choosing a swatch.
    menu.onmousedown=event=>event.preventDefault();
    const hide=()=>{if(menu.matches(':popover-open'))menu.hidePopover();};
    window.addEventListener('resize',hide);
    if(trigger===selection)new MutationObserver(hide).observe(toolbar,{attributes:true,attributeFilter:['hidden']});
    else trigger.closest('dialog').addEventListener('close',hide);
  }
  picker.oninput=()=>{hex.value=picker.value.toUpperCase();};
  hex.oninput=()=>{if(hex.validity.valid)picker.value='#'+hex.value.replace(/^#/,'');};
  document.querySelector('#custom-color-form').onsubmit=event=>{
    event.preventDefault();
    const color='#'+hex.value.replace(/^#/,'').toLowerCase();
    if(!valid(color))return;
    if(!presets.has(color))custom.add(color);
    choose(addingTo,color);dialog.close();
    try{localStorage.setItem(storageKey,JSON.stringify([...custom]));}
    catch{notify('设置未保存：浏览器存储不可用，请检查后重试。',true);}
  };
  return {
    get selection(){return selection.value;},
    get note(){return note.value;},
    startNote(annotation){choose(note,annotation?.color||selection.value);}
  };
}
