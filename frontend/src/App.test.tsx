import {afterEach,describe,expect,it,vi} from 'vitest'
import {cleanup,fireEvent,render,screen,waitFor} from '@testing-library/react'
import App from './App'
afterEach(()=>{cleanup();vi.restoreAllMocks()})
describe('ExamForge interface',()=>{
 it('loads records and navigates to the question bank',async()=>{
  vi.stubGlobal('fetch',vi.fn(async(input:RequestInfo|URL)=>{const url=String(input);const data=url.endsWith('/blueprints')?[{id:1,name:'TOC sample',source_code:'EXAM',subject:'Theory of Computation'}]:[];return new Response(JSON.stringify(data),{status:200,headers:{'Content-Type':'application/json'}})}))
  render(<App/>);await waitFor(()=>expect(screen.getByText('Backend connected')).toBeInTheDocument());fireEvent.click(screen.getByRole('button',{name:/Question bank/}));expect(screen.getByRole('heading',{name:'Question bank'})).toBeInTheDocument()
 })
 it('opens the question form from the bank',()=>{
  vi.stubGlobal('fetch',vi.fn(async()=>new Response('[]',{status:200,headers:{'Content-Type':'application/json'}})))
  render(<App/>);fireEvent.click(screen.getByRole('button',{name:/Question bank/}));fireEvent.click(screen.getByRole('button',{name:/Add question/}));expect(screen.getByRole('heading',{name:'Add question'})).toBeInTheDocument();expect(screen.getByLabelText('Question text')).toBeInTheDocument()
 })
 it('shows located tokens, AST and diagnostics after compilation',async()=>{
  vi.stubGlobal('fetch',vi.fn(async(input:RequestInfo|URL)=>{
   const url=String(input)
   const payload=url.endsWith('/compiler/compile')?{success:true,tokens:[{type:'EXAM',value:'EXAM',line:1,column:1}],ast:{node:'Exam',title:'TOC'},ir:null,diagnostics:[]}:[]
   return new Response(JSON.stringify(payload),{status:200,headers:{'Content-Type':'application/json'}})
  }))
  render(<App/>);fireEvent.click(screen.getByRole('button',{name:/Compile blueprint/}))
  expect(await screen.findByText('Located tokens')).toBeInTheDocument()
  expect(screen.getByText('AST structure')).toBeInTheDocument()
  expect(screen.getByText('EXAM', {exact:true})).toBeInTheDocument()
  expect(screen.getByText('No diagnostics. Lexical, syntax and semantic analysis completed.')).toBeInTheDocument()
 })
})
