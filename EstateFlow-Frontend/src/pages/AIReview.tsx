import { useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { useSearchParams } from "react-router-dom";
import { AlertTriangle, Check, ChevronRight, ClipboardCheck, X } from "lucide-react";
import { enquiryApi, extractionApi, errorMessage } from "../lib/api";
import type { CorrectionPayload, EnquiryListItem, Extraction } from "../types";
import StatusBadge from "../components/StatusBadge";

export default function AIReview() {
  const [params,setParams]=useSearchParams();
  const [selected,setSelected]=useState<number|null>(params.get("extraction")?Number(params.get("extraction")):null);
  const query=useQuery({queryKey:["enquiries","review-queue"],queryFn:()=>enquiryApi.list({limit:100,offset:0})});
  const queue=useMemo(()=> (query.data?.enquiries??[]).filter(e=>e.extraction_id&&e.extraction_status==="COMPLETED"&&e.review_status==="PENDING"),[query.data]);
  const active=queue.find(e=>e.extraction_id===selected)??queue[0]??null;
  const extractionQuery=useQuery({queryKey:["extraction",active?.extraction_id],queryFn:()=>extractionApi.get(active!.extraction_id!).then(r=>r.extraction),enabled:!!active?.extraction_id});
  return <div className="page-stack">
    <div className="page-heading"><div><div className="eyebrow">HUMAN-IN-THE-LOOP</div><h1>AI review workspace</h1><p>Inspect AI-generated information, make corrections and record a human decision.</p></div><div className="count-pill large">{queue.length} pending</div></div>
    <div className="notice"><AlertTriangle size={17}/><span><strong>Review before approval.</strong> AI-generated information is an assistant output, not a verified customer record.</span></div>
    {query.isError&&<div className="alert alert-error">{errorMessage(query.error)}</div>}
    <div className="review-layout">
      <section className="panel review-queue"><div className="panel-heading"><div><h2>Pending extractions</h2><p>Latest 100 enquiries · completed and not yet reviewed</p></div></div>
        {query.isLoading?<div className="loading-panel">Loading review queue…</div>:queue.length===0?<div className="empty-state"><div className="empty-mark"><ClipboardCheck size={22}/></div><p>No completed extractions are awaiting review in the loaded records.</p></div>:queue.map(item=><button key={item.enquiry_id} className={`queue-item ${active?.extraction_id===item.extraction_id?"queue-active":""}`} onClick={()=>{setSelected(item.extraction_id);setParams({extraction:String(item.extraction_id)})}}><div className="queue-item-top"><strong>{item.submitted_customer_name}</strong><span>#{item.enquiry_id}</span></div><div className="queue-item-bottom"><span>{item.enquiry_type} · Extraction #{item.extraction_id}</span><StatusBadge value={item.classification_status}/></div></button>)}
      </section>
      <section className="panel review-workspace">
        {!active?<div className="empty-state"><p>Select a pending extraction to review.</p></div>:extractionQuery.isLoading?<div className="loading-panel">Loading extraction…</div>:extractionQuery.isError?<div className="alert alert-error">{errorMessage(extractionQuery.error)}</div>:extractionQuery.data?<ReviewEditor item={active} extraction={extractionQuery.data} onComplete={async()=>{await query.refetch();await extractionQuery.refetch()}}/>:null}
      </section>
    </div>
    <p className="data-note">The review queue is derived from the latest 100 enquiry records because the backend does not currently provide a dedicated extraction-queue endpoint.</p>
  </div>;
}

function ReviewEditor({item,extraction,onComplete}:{item:EnquiryListItem;extraction:Extraction;onComplete:()=>Promise<void>}) {
  const qc=useQueryClient();
  const [reviewer,setReviewer]=useState("Demo Agent");
  const [reason,setReason]=useState("");
  const [notes,setNotes]=useState("");
  const [type,setType]=useState(extraction.corrected_enquiry_type??extraction.detected_enquiry_type??"");
  const [budget,setBudget]=useState(extraction.corrected_budget_amount??extraction.budget_amount??"");
  const [frequency,setFrequency]=useState(extraction.corrected_budget_frequency??extraction.budget_frequency??"UNKNOWN");
  const [approx,setApprox]=useState(extraction.corrected_budget_is_approximate??extraction.budget_is_approximate??false);
  const [viewing,setViewing]=useState(extraction.corrected_viewing_preference??extraction.viewing_preference??"");
  const [contact,setContact]=useState(extraction.corrected_contact_method??extraction.preferred_contact_method??"UNKNOWN");
  const [requirements,setRequirements]=useState((extraction.corrected_customer_requirements??extraction.customer_requirements??[]).join("\n"));
  const [feedback,setFeedback]=useState("");
  const correctionMutation=useMutation({mutationFn:()=> {
    const payload:CorrectionPayload={correction_reason:reason.trim(),reviewed_by:reviewer.trim()};
    if(type==="rental"||type==="sales")payload.corrected_enquiry_type=type;
    if(budget!=="")payload.corrected_budget_amount=Number(budget);
    if(frequency)payload.corrected_budget_frequency=frequency as CorrectionPayload["corrected_budget_frequency"];
    payload.corrected_budget_is_approximate=approx;
    if(viewing.trim())payload.corrected_viewing_preference=viewing.trim();
    if(contact)payload.corrected_contact_method=contact as CorrectionPayload["corrected_contact_method"];
    if(requirements.trim())payload.corrected_customer_requirements=requirements.split("\n").map(v=>v.trim()).filter(Boolean);
    return extractionApi.correct(extraction.extraction_id,payload);
  },onSuccess:async()=>{setFeedback("Corrections saved. Review the updated information before making a decision.");await qc.invalidateQueries({queryKey:["enquiry"]});await qc.invalidateQueries({queryKey:["extraction"]});}});
  const reviewMutation=useMutation({mutationFn:(decision:"APPROVED"|"REJECTED")=>extractionApi.review(extraction.extraction_id,{decision,reviewed_by:reviewer.trim(),review_notes:notes.trim()||null}),onSuccess:async()=>{setFeedback("Review decision recorded successfully.");await qc.invalidateQueries({queryKey:["enquiries"]});await onComplete();}});
  const hasCorrection=type!==""||budget!==""||frequency!== "UNKNOWN"||viewing.trim()!==""||contact!=="UNKNOWN"||requirements.trim()!=="";
  const canCorrect=reason.trim().length>=5&&reviewer.trim().length>=2&&hasCorrection;
  const canReview=reviewer.trim().length>=2;
  return <div className="review-editor">
    <div className="review-title"><div><div className="eyebrow">EXTRACTION #{extraction.extraction_id}</div><h2>{item.submitted_customer_name}</h2><p>Enquiry #{item.enquiry_id} · {item.enquiry_type}</p></div><StatusBadge value={extraction.review_status}/></div>
    <div className="classification-callout"><div><small>Customer selected</small><strong>{item.enquiry_type}</strong></div><ChevronRight size={18}/><div><small>AI detected</small><strong>{extraction.detected_enquiry_type??"Unknown"}</strong></div><StatusBadge value={extraction.classification_status}/></div>
    {(extraction.requires_human_review||extraction.classification_status!=="MATCH")&&<div className="alert alert-warning"><AlertTriangle size={16}/>Check the classification and extracted details against the original enquiry.</div>}
    <div className="original-message"><small>ORIGINAL CUSTOMER MESSAGE</small><p>{item.message}</p></div>
    <div className="review-section-heading"><h3>Review extracted information</h3><span>Values are prefilled from AI output and any saved corrections.</span></div>
    <div className="form-grid compact">
      <label className="field"><span>Corrected enquiry type</span><select value={type} onChange={e=>setType(e.target.value)}><option value="">No change</option><option value="rental">Rental</option><option value="sales">Sales</option></select></label>
      <label className="field"><span>Budget amount (£)</span><input type="number" min="0" step="0.01" value={budget} onChange={e=>setBudget(e.target.value)} placeholder="Not identified"/></label>
      <label className="field"><span>Budget frequency</span><select value={frequency} onChange={e=>setFrequency(e.target.value)}><option value="UNKNOWN">Unknown</option><option value="MONTHLY">Monthly</option><option value="WEEKLY">Weekly</option><option value="TOTAL">Total</option></select></label>
      <label className="field"><span>Preferred contact</span><select value={contact} onChange={e=>setContact(e.target.value)}><option value="UNKNOWN">Unknown</option><option value="EMAIL">Email</option><option value="PHONE">Phone</option></select></label>
      <label className="field full"><span>Viewing preference</span><input value={viewing} onChange={e=>setViewing(e.target.value)} placeholder="Not identified"/></label>
      <label className="field full"><span>Customer requirements <em>One per line</em></span><textarea rows={3} value={requirements} onChange={e=>setRequirements(e.target.value)} placeholder="Garden&#10;Parking&#10;Two bedrooms"/></label>
      <label className="field check-field full"><input type="checkbox" checked={approx} onChange={e=>setApprox(e.target.checked)}/><span>Budget is approximate</span></label>
      <label className="field full"><span>Correction reason <em>Required when saving corrections · minimum 5 characters</em></span><textarea rows={2} value={reason} onChange={e=>setReason(e.target.value)} placeholder="Explain why the extracted information needs changing."/></label>
      <label className="field full"><span>Reviewer name *</span><input value={reviewer} onChange={e=>setReviewer(e.target.value)} minLength={2}/></label>
    </div>
    {correctionMutation.isError&&<div className="alert alert-error">{errorMessage(correctionMutation.error)}</div>}
    {reviewMutation.isError&&<div className="alert alert-error">{errorMessage(reviewMutation.error)}</div>}
    {feedback&&<div className="alert alert-success">{feedback}</div>}
    <div className="review-actions"><button className="button button-secondary" disabled={!canCorrect||correctionMutation.isPending||extraction.review_status!=="PENDING"} onClick={()=>correctionMutation.mutate()}>{correctionMutation.isPending?"Saving…":"Save corrections"}</button></div>
    <div className="review-decision"><div><h3>Record human decision</h3><p>Approval and rejection are final for this extraction under the current backend rules.</p></div><label className="field"><span>Review notes</span><textarea rows={2} value={notes} onChange={e=>setNotes(e.target.value)} placeholder="Optional notes for the review record."/></label><div className="decision-buttons"><button className="button button-danger" disabled={!canReview||reviewMutation.isPending||extraction.review_status!=="PENDING"} onClick={()=>{if(window.confirm("Reject this extraction? This decision cannot be changed through the current API."))reviewMutation.mutate("REJECTED")}}><X size={15}/> Reject</button><button className="button button-primary" disabled={!canReview||reviewMutation.isPending||extraction.review_status!=="PENDING"} onClick={()=>{if(window.confirm("Approve this extraction? Confirm that you have checked the information."))reviewMutation.mutate("APPROVED")}}><Check size={15}/> Approve</button></div></div>
  </div>;
}
