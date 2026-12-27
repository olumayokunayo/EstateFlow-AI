import { useState } from "react";
import { useMutation, useQueryClient } from "@tanstack/react-query";
import { useNavigate } from "react-router-dom";
import { ArrowLeft, Send } from "lucide-react";
import { enquiryApi, errorMessage } from "../lib/api";
import type { EnquiryType } from "../types";

export default function NewEnquiry() {
  const navigate=useNavigate(); const qc=useQueryClient();
  const [name,setName]=useState("");const [email,setEmail]=useState("");const [phone,setPhone]=useState("");const [reference,setReference]=useState("");const [type,setType]=useState<EnquiryType>("rental");const [message,setMessage]=useState("");
  const mutation=useMutation({mutationFn:()=>enquiryApi.create({customer_name:name.trim(),email:email.trim()||null,phone:phone.trim()||null,property_reference:reference.trim()||null,enquiry_type:type,message:message.trim()}),onSuccess:async data=>{await qc.invalidateQueries({queryKey:["enquiries"]});navigate(`/enquiries/${data.enquiry_id}`,{state:{created:true}})}});
  const valid=name.trim().length>=2&&(email.trim().length>0||phone.trim().length>0)&&message.trim().length>=10;
  return <div className="page-stack narrow-page">
    <button className="back-link" onClick={()=>navigate("/enquiries")}><ArrowLeft size={16}/> Back to enquiries</button>
    <div className="page-heading"><div><div className="eyebrow">ENQUIRY MANAGEMENT</div><h1>Create an enquiry</h1><p>Capture the customer's original message. AI extraction runs through the existing backend workflow.</p></div></div>
    <form className="panel form-panel" onSubmit={e=>{e.preventDefault();mutation.mutate()}}>
      <div className="form-section-title"><span>01</span><div><h2>Customer details</h2><p>Provide a name and at least one contact method.</p></div></div>
      <div className="form-grid"><label className="field full"><span>Customer full name *</span><input required minLength={2} value={name} onChange={e=>setName(e.target.value)} placeholder="e.g. Alex Morgan"/></label><label className="field"><span>Email address</span><input type="email" value={email} onChange={e=>setEmail(e.target.value)} placeholder="alex@example.com"/></label><label className="field"><span>Phone number</span><input value={phone} onChange={e=>setPhone(e.target.value)} placeholder="+44 7700 900000"/></label><label className="field full"><span>Property reference <em>Optional</em></span><input value={reference} onChange={e=>setReference(e.target.value)} placeholder="e.g. EF-2048"/></label></div>
      <div className="form-divider"/>
      <div className="form-section-title"><span>02</span><div><h2>Enquiry information</h2><p>Choose the customer's enquiry type and preserve their message.</p></div></div>
      <div className="field"><span>Enquiry type *</span><div className="choice-row"><button type="button" className={`choice ${type==="rental"?"selected":""}`} onClick={()=>setType("rental")}>Rental enquiry</button><button type="button" className={`choice ${type==="sales"?"selected":""}`} onClick={()=>setType("sales")}>Sales enquiry</button></div></div>
      <label className="field"><span>Original customer message *</span><textarea required minLength={10} rows={6} value={message} onChange={e=>setMessage(e.target.value)} placeholder="Paste or enter the customer's original enquiry here…"/></label>
      <div className="notice notice-soft"><span>AI will analyse the original message after it is saved. Any classification mismatch or uncertainty will be flagged for agent review.</span></div>
      {mutation.isError&&<div className="alert alert-error">{errorMessage(mutation.error)}</div>}
      <div className="form-actions"><button type="button" className="button button-secondary" onClick={()=>navigate("/enquiries")}>Cancel</button><button className="button button-primary" disabled={!valid||mutation.isPending}><Send size={15}/>{mutation.isPending?"Submitting…":"Submit enquiry"}</button></div>
    </form>
  </div>;
}
