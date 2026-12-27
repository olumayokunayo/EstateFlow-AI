import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import type { EnquiryListItem } from "../types";
import StatusBadge from "./StatusBadge";

export default function EnquiryTable({items,loading}:{items:EnquiryListItem[];loading:boolean}) {
  if (loading) return <div className="table-loading"><div/><div/><div/><div/></div>;
  if (!items.length) return <div className="empty-state"><p>No enquiries found. Try changing your filters or submit a new enquiry.</p></div>;
  return <div className="table-scroll"><table className="data-table"><thead><tr><th>Customer</th><th>Type</th><th>Property</th><th>Submitted</th><th>Enquiry status</th><th>AI status</th><th></th></tr></thead><tbody>
    {items.map((item)=><tr key={item.enquiry_id}>
      <td><div className="customer-cell"><span className="customer-avatar">{item.submitted_customer_name.split(" ").map(p=>p[0]).slice(0,2).join("").toUpperCase()}</span><div><strong>{item.submitted_customer_name}</strong><small>#{item.enquiry_id}</small></div></div></td>
      <td><StatusBadge value={item.enquiry_type}/></td><td>{item.property_reference || <span className="muted">Not provided</span>}</td>
      <td>{new Date(item.created_at).toLocaleDateString("en-GB",{day:"2-digit",month:"short",year:"numeric"})}</td>
      <td><StatusBadge value={item.enquiry_status}/></td><td><StatusBadge value={item.ai_processing_status}/></td>
      <td><Link className="table-action" to={`/enquiries/${item.enquiry_id}`} aria-label={`View enquiry ${item.enquiry_id}`}><ArrowUpRight size={16}/></Link></td>
    </tr>)}
  </tbody></table></div>;
}
