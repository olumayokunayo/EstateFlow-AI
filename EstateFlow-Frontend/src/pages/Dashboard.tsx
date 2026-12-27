import type { ReactNode } from "react";
import { useQuery } from "@tanstack/react-query";
import { ArrowUpRight, ClipboardList, Clock3, ShieldAlert, Users, ArrowRight, RefreshCw, ChartNoAxesCombined } from "lucide-react";
import { Link } from "react-router-dom";
import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from "recharts";
import { enquiryApi, errorMessage } from "../lib/api";

const colours = ["#1c6b64", "#8ca9a4", "#d6a35c", "#718096", "#c56b5d"];

export default function Dashboard() {
  const query = useQuery({ queryKey: ["enquiries", "dashboard"], queryFn: () => enquiryApi.list({ limit: 100, offset: 0 }) });
  const items = query.data?.enquiries ?? [];
  const pending = items.filter((e) => e.review_status === "PENDING" && e.extraction_status === "COMPLETED");
  const failed = items.filter((e) => e.ai_processing_status === "FAILED");
  const newCount = items.filter((e) => e.enquiry_status === "NEW").length;
  const rental = items.filter((e) => e.enquiry_type === "rental").length;
  const sales = items.filter((e) => e.enquiry_type === "sales").length;
  const chart = [
    { name: "Rental", value: rental },
    { name: "Sales", value: sales },
  ].filter((item) => item.value > 0);
  const actionItems = items.filter((e) => e.customer_match_status === "REVIEW_REQUIRED" || e.classification_status === "CONFLICT" || e.classification_status === "UNCERTAIN" || e.ai_processing_status === "FAILED");

  return (
    <div className="page-stack">
      <div className="page-heading">
        <div><div className="eyebrow">YOUR WORKSPACE</div><h1>Good to see you</h1><p>Here’s an overview of the enquiries in your workspace.</p></div>
        <button className="button button-secondary" onClick={() => void query.refetch()}><RefreshCw size={15}/> Refresh data</button>
      </div>
      {query.isError && <div className="alert alert-error">{errorMessage(query.error)} <span>Start the backend at 127.0.0.1:8000.</span></div>}
      <div className="notice"><ShieldAlert size={17}/><span><strong>Human oversight is active.</strong> AI-generated information remains pending until an agent reviews it.</span></div>
      <section className="kpi-grid">
        <Kpi title="Enquiries loaded" value={query.isLoading ? "—" : items.length.toString()} note="Latest 100 records maximum" icon={<ClipboardList/>}/>
        <Kpi title="New enquiries" value={query.isLoading ? "—" : newCount.toString()} note="In the loaded records" icon={<Clock3/>}/>
        <Kpi title="Awaiting AI review" value={query.isLoading ? "—" : pending.length.toString()} note="Completed extractions · pending decision" icon={<ShieldAlert/>} accent/>
        <Kpi title="AI processing failed" value={query.isLoading ? "—" : failed.length.toString()} note="Requires manual attention" icon={<Users/>}/>
      </section>
      <div className="dashboard-grid">
        <section className="panel">
          <div className="panel-heading"><div><h2>Enquiry mix</h2><p>Rental and sales distribution in the loaded records</p></div><span className="panel-icon"><ChartNoAxesCombined size={18}/></span></div>
          {query.isLoading ? <div className="skeleton skeleton-chart"/> : chart.length ? <div className="chart-wrap">
            <ResponsiveContainer width="100%" height={230}>
              <PieChart><Pie data={chart} dataKey="value" nameKey="name" innerRadius={62} outerRadius={88} paddingAngle={4}>{chart.map((entry, i) => <Cell key={entry.name} fill={colours[i]}/>)}</Pie><Tooltip/></PieChart>
            </ResponsiveContainer>
            <div className="chart-legend">{chart.map((entry, i) => <div key={entry.name}><span style={{background:colours[i]}}/>{entry.name}<strong>{entry.value}</strong></div>)}</div>
          </div> : <Empty text="No enquiry data is available yet."/>}
        </section>
        <section className="panel">
          <div className="panel-heading"><div><h2>Needs attention</h2><p>Potential issues surfaced by the backend</p></div><span className="count-pill">{actionItems.length}</span></div>
          {query.isLoading ? <div className="skeleton skeleton-list"/> : actionItems.length ? <div className="attention-list">{actionItems.slice(0,5).map((item) => <Link to={`/enquiries/${item.enquiry_id}`} className="attention-row" key={item.enquiry_id}><div className="attention-dot"/><div className="attention-copy"><strong>{item.submitted_customer_name}</strong><span>Enquiry #{item.enquiry_id} · {item.ai_processing_status === "FAILED" ? "AI processing failed" : item.customer_match_status === "REVIEW_REQUIRED" ? "Customer match needs review" : "Classification needs review"}</span></div><ArrowRight size={16}/></Link>)}</div> : <Empty text="No flagged items in the loaded records."/>}
          <Link className="text-link" to="/ai-review">Open AI review queue <ArrowUpRight size={15}/></Link>
        </section>
      </div>
      <section className="panel">
        <div className="panel-heading"><div><h2>Recent enquiries</h2><p>Latest records returned by the API</p></div><Link className="text-link" to="/enquiries">View all enquiries <ArrowUpRight size={15}/></Link></div>
        <EnquiryTable items={items.slice(0,6)} loading={query.isLoading}/>
      </section>
      <p className="data-note">Dashboard figures are calculated from the latest API page (up to 100 records). The current backend does not expose global aggregate counts or time-series analytics.</p>
    </div>
  );
}

function Kpi({title,value,note,icon,accent=false}:{title:string;value:string;note:string;icon:ReactNode;accent?:boolean}) {
  return <div className={`kpi-card ${accent ? "kpi-accent" : ""}`}><div className="kpi-top"><span>{title}</span><span className="kpi-icon">{icon}</span></div><strong className="kpi-value">{value}</strong><small>{note}</small></div>;
}
function Empty({text}:{text:string}) { return <div className="empty-state"><div className="empty-mark"><ClipboardList size={21}/></div><p>{text}</p></div>; }
import EnquiryTable from "../components/EnquiryTable";
