import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Search, SlidersHorizontal, Plus, ChevronLeft, ChevronRight } from "lucide-react";
import { Link } from "react-router-dom";
import { enquiryApi, errorMessage } from "../lib/api";
import EnquiryTable from "../components/EnquiryTable";

export default function Enquiries() {
  const [type,setType]=useState(""); const [status,setStatus]=useState(""); const [ai,setAi]=useState(""); const [match,setMatch]=useState(""); const [page,setPage]=useState(0); const [search,setSearch]=useState("");
  const limit=20;
  const query=useQuery({queryKey:["enquiries",{type,status,ai,match,page}],queryFn:()=>enquiryApi.list({enquiry_type:type||undefined,enquiry_status:status||undefined,ai_processing_status:ai||undefined,customer_match_status:match||undefined,limit,offset:page*limit})});
  const rows=(query.data?.enquiries??[]).filter(e=>!search||[e.submitted_customer_name,e.submitted_email??"",e.property_reference??"",String(e.enquiry_id)].some(v=>v.toLowerCase().includes(search.toLowerCase())));
  const reset=()=>{setType("");setStatus("");setAi("");setMatch("");setPage(0);setSearch("");};
  return <div className="page-stack">
    <div className="page-heading"><div><div className="eyebrow">WORKSPACE / RECORDS</div><h1>Enquiries</h1><p>Review and manage incoming property enquiries.</p></div><Link className="button button-primary" to="/enquiries/new"><Plus size={16}/> New enquiry</Link></div>
    <section className="panel">
      <div className="toolbar"><div className="search-box"><Search size={17}/><input value={search} onChange={e=>setSearch(e.target.value)} placeholder="Search this page by customer, email, property or ID"/></div><button className="button button-quiet" onClick={reset}><SlidersHorizontal size={15}/> Clear filters</button></div>
      <div className="filter-grid">
        <Filter label="Enquiry type" value={type} set={v=>{setType(v);setPage(0)}} options={[["rental","Rental"],["sales","Sales"]]}/>
        <Filter label="Enquiry status" value={status} set={v=>{setStatus(v);setPage(0)}} options={["NEW","UNDER_REVIEW","AWAITING_INFORMATION","CONTACTED","VIEWING_ARRANGED","CLOSED"].map(v=>[v,v.replaceAll("_"," ")])}/>
        <Filter label="AI processing" value={ai} set={v=>{setAi(v);setPage(0)}} options={["PENDING","PROCESSING","AWAITING_REVIEW","FAILED"].map(v=>[v,v.replaceAll("_"," ")])}/>
        <Filter label="Customer match" value={match} set={v=>{setMatch(v);setPage(0)}} options={["NOT_CHECKED","NEW_CUSTOMER","MATCHED","REVIEW_REQUIRED"].map(v=>[v,v.replaceAll("_"," ")])}/>
      </div>
      {query.isError&&<div className="alert alert-error">{errorMessage(query.error)}</div>}
      <div className="table-meta"><span>{query.isLoading?"Loading records…":`${rows.length} record${rows.length===1?"":"s"} displayed on this page`}</span><span>Page {page+1} · {limit} per page</span></div>
      <EnquiryTable items={rows} loading={query.isLoading}/>
      <div className="pagination"><button className="button button-secondary" disabled={page===0||query.isFetching} onClick={()=>setPage(p=>p-1)}><ChevronLeft size={15}/> Previous</button><button className="button button-secondary" disabled={!query.data||query.data.enquiries.length<limit||query.isFetching} onClick={()=>setPage(p=>p+1)}>Next <ChevronRight size={15}/></button></div>
      <p className="data-note">Pagination uses the backend's limit and offset. Search filters the currently loaded page only; the API does not currently provide server-side text search or a total-record count.</p>
    </section>
  </div>;
}
function Filter({label,value,set,options}:{label:string;value:string;set:(v:string)=>void;options:string[][]}) {
  return <label className="field"><span>{label}</span><select value={value} onChange={e=>set(e.target.value)}><option value="">All</option>{options.map(([v,l])=><option value={v} key={v}>{l}</option>)}</select></label>;
}
