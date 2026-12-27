import { useQuery } from "@tanstack/react-query";
import { Users, Mail, Phone } from "lucide-react";
import { Link } from "react-router-dom";
import { enquiryApi, errorMessage } from "../lib/api";
import StatusBadge from "../components/StatusBadge";

export default function Customers() {
  const query=useQuery({queryKey:["enquiries","customers-derived"],queryFn:()=>enquiryApi.list({limit:100,offset:0})});
  const map=new Map<number,{id:number;name:string;email:string|null;phone:string|null;count:number;last:string;match:string}>();
  for(const e of query.data?.enquiries??[]){
    if(e.customer_id===null)continue;
    const current=map.get(e.customer_id);
    if(current){current.count+=1;if(new Date(e.created_at)>new Date(current.last))current.last=e.created_at;}
    else map.set(e.customer_id,{id:e.customer_id,name:e.customer_full_name??e.submitted_customer_name,email:e.submitted_email,phone:e.submitted_phone,count:1,last:e.created_at,match:e.customer_match_status});
  }
  const customers=[...map.values()].sort((a,b)=>a.name.localeCompare(b.name));
  return <div className="page-stack">
    <div className="page-heading"><div><div className="eyebrow">WORKSPACE / RELATIONSHIPS</div><h1>Customers</h1><p>Customer records inferred from the latest enquiries returned by the API.</p></div><span className="count-pill large">{customers.length} linked records</span></div>
    <div className="notice"><Users size={17}/><span>The current backend has no dedicated customer-list endpoint. This view groups customer IDs found in the latest 100 enquiry records; it is not a complete customer directory.</span></div>
    {query.isError&&<div className="alert alert-error">{errorMessage(query.error)}</div>}
    <section className="panel"><div className="panel-heading"><div><h2>Customer records</h2><p>Only customers linked to enquiries in the loaded page are shown.</p></div></div>
      {query.isLoading?<div className="loading-panel">Loading customer records…</div>:!customers.length?<div className="empty-state"><p>No linked customer records were found in the latest enquiry page.</p></div>:<div className="table-scroll"><table className="data-table"><thead><tr><th>Customer</th><th>Contact</th><th>Enquiries in page</th><th>Last enquiry</th><th>Match status</th><th></th></tr></thead><tbody>{customers.map(c=><tr key={c.id}><td><div className="customer-cell"><span className="customer-avatar">{c.name.split(" ").map(x=>x[0]).slice(0,2).join("").toUpperCase()}</span><div><strong>{c.name}</strong><small>Customer #{c.id}</small></div></div></td><td><div className="contact-stack">{c.email&&<span><Mail size={13}/>{c.email}</span>}{c.phone&&<span><Phone size={13}/>{c.phone}</span>}</div></td><td>{c.count}</td><td>{new Date(c.last).toLocaleDateString("en-GB")}</td><td><StatusBadge value={c.match}/></td><td><Link className="text-link" to="/enquiries">View enquiries</Link></td></tr>)}</tbody></table></div>}
    </section>
  </div>;
}
