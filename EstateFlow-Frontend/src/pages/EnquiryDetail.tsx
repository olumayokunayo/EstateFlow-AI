import { useQuery } from "@tanstack/react-query";
import { Link, useParams } from "react-router-dom";
import { ArrowLeft, AlertTriangle, Mail, Phone, Sparkles, ShieldCheck } from "lucide-react";
import { enquiryApi, errorMessage } from "../lib/api";
import StatusBadge from "../components/StatusBadge";

export default function EnquiryDetail() {
  const id=Number(useParams().id);
  const query=useQuery({queryKey:["enquiry",id],queryFn:()=>enquiryApi.get(id),enabled:Number.isInteger(id)&&id>0});
  if(query.isLoading)return <div className="panel loading-panel">Loading enquiry details…</div>;
  if(query.isError||!query.data)return <div className="page-stack"><Link className="back-link" to="/enquiries"><ArrowLeft size={16}/> Back to enquiries</Link><div className="alert alert-error">{errorMessage(query.error)}</div></div>;
  const {enquiry,ai_extraction:ex,approved_information:approved}=query.data;
  return <div className="page-stack">
    <Link className="back-link" to="/enquiries"><ArrowLeft size={16}/> Back to enquiries</Link>
    <div className="page-heading"><div><div className="eyebrow">ENQUIRY #{enquiry.enquiry_id}</div><h1>{enquiry.customer_full_name||enquiry.submitted_customer_name}</h1><p>Submitted {new Date(enquiry.created_at).toLocaleString("en-GB")}</p></div><div className="heading-badges"><StatusBadge value={enquiry.enquiry_status}/><StatusBadge value={enquiry.ai_processing_status}/></div></div>
    <div className="detail-grid">
      <div className="page-stack">
        <section className="panel"><div className="panel-heading"><div><h2>Original enquiry</h2><p>Customer-submitted information · preserved as received</p></div><span className="panel-icon"><Mail size={18}/></span></div><div className="message-box">{enquiry.message}</div><div className="detail-meta"><div><small>Enquiry type</small><StatusBadge value={enquiry.enquiry_type}/></div><div><small>Property reference</small><strong>{enquiry.property_reference||"Not provided"}</strong></div></div></section>
        <section className="panel"><div className="panel-heading"><div><h2>AI extraction</h2><p>Structured information generated from the original message</p></div><span className="panel-icon"><Sparkles size={18}/></span></div>
          {!ex?<div className="empty-state"><p>No extraction record is available for this enquiry.</p></div>:<>
            <div className="detail-meta"><div><small>Extraction status</small><StatusBadge value={ex.extraction_status}/></div><div><small>Review status</small><StatusBadge value={ex.review_status}/></div><div><small>Classification</small><StatusBadge value={ex.classification_status}/></div></div>
            {(ex.requires_human_review||ex.classification_status==="CONFLICT"||ex.classification_status==="UNCERTAIN")&&<div className="alert alert-warning"><AlertTriangle size={17}/><span>This extraction requires human attention. Compare the AI-detected type with the customer's selected enquiry type.</span></div>}
            {ex.error_message&&<div className="alert alert-error">{ex.error_message}</div>}
            <div className="extraction-grid">
              <Info label="AI-detected type" value={ex.detected_enquiry_type}/>
              <Info label="Budget" value={ex.budget_amount==null?"Not identified":`${ex.budget_is_approximate?"Approx. ":""}£${ex.budget_amount.toLocaleString("en-GB")} · ${ex.budget_frequency??"Frequency unknown"}`}/>
              <Info label="Viewing preference" value={ex.viewing_preference}/>
              <Info label="Preferred contact" value={ex.preferred_contact_method}/>
            </div>
            <div className="list-columns"><div><h3>Customer requirements</h3><Pills values={ex.customer_requirements}/></div><div><h3>Missing information</h3><Pills values={ex.missing_information}/></div></div>
            {ex.review_status==="PENDING"&&ex.extraction_status==="COMPLETED"&&<Link className="button button-primary" to={`/ai-review?extraction=${ex.extraction_id}`}>Review AI extraction</Link>}
            {approved&&<div className="approved-box"><ShieldCheck size={18}/><div><strong>Approved information available</strong><p>The backend has returned approved extraction data for this enquiry.</p><pre>{JSON.stringify(approved,null,2)}</pre></div></div>}
          </>}
        </section>
      </div>
      <aside className="page-stack">
        <section className="panel"><div className="panel-heading"><div><h2>Customer</h2><p>Submitted contact details</p></div></div><div className="customer-profile"><div className="large-avatar">{(enquiry.customer_full_name||enquiry.submitted_customer_name).split(" ").map(x=>x[0]).slice(0,2).join("").toUpperCase()}</div><strong>{enquiry.customer_full_name||enquiry.submitted_customer_name}</strong><small>Customer ID: {enquiry.customer_id??"Not linked"}</small></div><div className="contact-line"><Mail size={16}/><span>{enquiry.customer_email||enquiry.submitted_email||"No email provided"}</span></div><div className="contact-line"><Phone size={16}/><span>{enquiry.customer_phone||enquiry.submitted_phone||"No phone provided"}</span></div><div className="detail-meta vertical"><div><small>Customer match status</small><StatusBadge value={enquiry.customer_match_status}/></div></div></section>
        <section className="panel"><div className="panel-heading"><div><h2>Workflow</h2><p>Current backend statuses</p></div></div><div className="workflow-item"><span className="workflow-number">1</span><div><strong>Enquiry received</strong><small>Original submission saved</small></div><StatusBadge value="COMPLETED"/></div><div className="workflow-item"><span className="workflow-number">2</span><div><strong>AI processing</strong><small>Extraction workflow</small></div><StatusBadge value={enquiry.ai_processing_status}/></div><div className="workflow-item"><span className="workflow-number">3</span><div><strong>Human review</strong><small>Agent decision</small></div><StatusBadge value={ex?.review_status??"PENDING"}/></div></section>
      </aside>
    </div>
  </div>;
}
function Info({label,value}:{label:string;value:string|number|boolean|null|undefined}){return <div className="info-field"><small>{label}</small><strong>{value===null||value===undefined||value===""?"Not identified":String(value)}</strong></div>}
function Pills({values}:{values:string[]|null|undefined}){return values?.length?<div className="pills">{values.map((v,i)=><span key={`${v}-${i}`}>{v}</span>)}</div>:<p className="muted">None identified</p>}
