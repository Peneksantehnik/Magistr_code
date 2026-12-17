import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js/lib/core'
import python from 'highlight.js/lib/languages/python'
import bash from 'highlight.js/lib/languages/bash'
import xml from 'highlight.js/lib/languages/xml'
import javascript from 'highlight.js/lib/languages/javascript'
import css from 'highlight.js/lib/languages/css'
import json from 'highlight.js/lib/languages/json'
import {esc} from './ui.js'
hljs.registerLanguage('python',python)
hljs.registerLanguage('bash',bash)
hljs.registerLanguage('xml',xml)
hljs.registerLanguage('javascript',javascript)
hljs.registerLanguage('css',css)
hljs.registerLanguage('json',json)
export function highlight(text,path){
  if(path==='xml'||path==='html')return hljs.highlight(text,{language:'xml'}).value
  if(['javascript','js','css','json'].includes(path))return hljs.highlight(text,{language:path==='js'?'javascript':path}).value
  if(path==='bash'||path.endsWith('.sh'))return hljs.highlight(text,{language:'bash'}).value
  if(!path.endsWith('.py')&&path!=='python')return esc(text)
  return hljs.highlight(text,{language:'python'}).value
}
const md=new MarkdownIt({html:false,linkify:false,highlight}).disable('image')
md.validateLink=url=>/^https:\/\/[a-z0-9.-]+\//i.test(url)
md.renderer.rules.link_open=(tokens,i,options,env,self)=>{
  tokens[i].attrSet('target','_blank')
  tokens[i].attrSet('rel','noopener noreferrer')
  return self.renderToken(tokens,i,options)
}
export function markdown(text){
  const env={}
  const tokens=md.parse(text,env)
  for(const token of tokens){
    if(token.type==='heading_open'||token.type==='heading_close')
      token.tag='h'+Math.min(Number(token.tag.slice(1))+2,6)
  }
  return md.renderer.render(tokens,md.options,env)
}
