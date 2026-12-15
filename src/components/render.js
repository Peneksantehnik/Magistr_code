import MarkdownIt from 'markdown-it'
import hljs from 'highlight.js/lib/core'
import python from 'highlight.js/lib/languages/python'
import {esc} from './ui.js'
hljs.registerLanguage('python',python)
export function highlight(text,path){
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
  return md.render(text.replace(/^(#{1,6}) /gm,(h,marks)=>'#'.repeat(Math.min(marks.length+2,6))+' '))
}
