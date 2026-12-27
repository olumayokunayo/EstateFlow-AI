import { useQuery } from "@tanstack/react-query";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { ChartNoAxesCombined } from "lucide-react";
import { enquiryApi, errorMessage } from "../lib/api";

export default function Analytics() {
  const query=useQuery({queryKey:["enquiries","analytics"],queryFn:()=>enquiryApi.list({limit:100,offset:0})});
  const items=query.data?.enquiries??[];
  const statuses=["NEW","UNDER_REVIEW","AWAITING_INFORMATION","CONTACTED","VIEWING_ARRANGED","CLOSED"];
  const data=statuses.map(status=>({status:status.replaceAll("_"," "),count:items.filter(e=>e.enquiry_status===status).length}));
  const ai=["PENDING","PROCESSING","AWAITING_REVIEW","FAILED"].map(status=>({status:status.replaceAll("_"," "),count:items.filter(e=>e.ai_processing_status===status).length}));
  const total=items.length;
  return <div className="page-stack">
    <div className="page-heading"><div><div className="eyebrow">OPERATIONAL INSIGHTS</div><h1>Analytics</h1><p>A snapshot of enquiry workflow activity.</p></div></div>
    <div className="notice"><ChartNoAxesCombined size={17}/><span>These charts describe the latest API page only (up to 100 records), not the full database. The backend does not currently expose aggregate or historical analytics endpoints.</span></div>
    {query.isError&&<div className="alert alert-error">{errorMessage(query.error)}</div>}
    <div className="kpi-grid three"><div className="kpi-card"><div className="kpi-top"><span>Records loaded</span></div><strong className="kpi-value">{query.isLoading?"—":total}</strong><small>Latest API page</small></div><div className="kpi-card"><div className="kpi-top"><span>Rental enquiries</span></div><strong className="kpi-value">{query.isLoading?"—":items.filter(e=>e.enquiry_type==="rental").length}</strong><small>In loaded records</small></div><div className="kpi-card"><div className="kpi-top"><span>Sales enquiries</span></div><strong className="kpi-value">{query.isLoading?"—":items.filter(e=>e.enquiry_type==="sales").length}</strong><small>In loaded records</small></div></div>
    <div className="dashboard-grid">
      <section className="panel"><div className="panel-heading"><div><h2>Enquiry status distribution</h2><p>Operational progress in loaded records</p></div></div>{query.isLoading?<div className="skeleton skeleton-chart"/>:<ResponsiveContainer width="100%" height={280}><BarChart data={data} margin={{top:10,right:10,left:-20,bottom:30}}><CartesianGrid strokeDasharray="3 3" vertical={false}/><XAxis dataKey="status" angle={-18} textAnchor="end" interval={0} fontSize={10}/><YAxis allowDecimals={false}/><Tooltip/><Bar dataKey="count" fill="#1c6b64" radius={[5,5,0,0]}/></BarChart></ResponsiveContainer>}</section>
      <section className="panel"><div className="panel-heading"><div><h2>AI processing</h2><p>Separate from enquiry business status</p></div></div>{ai.map(a=><div className="metric-row" key={a.status}><span>{a.status}</span><strong>{a.count}</strong><div className="metric-track"><i style={{width:`${total? a.count/total*100:0}%`}}/></div></div>)}</section>
    </div>
  </div>;
}
