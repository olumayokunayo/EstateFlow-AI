import { useQuery } from "@tanstack/react-query";
import { CheckCircle2, Server, ShieldAlert } from "lucide-react";
import { api } from "../lib/api";

export default function Settings() {
  const health=useQuery({queryKey:["health"],queryFn:async()=>(await api.get<{status:string}>("/health")).data,retry:0});
  return <div className="page-stack"><div className="page-heading"><div><div className="eyebrow">WORKSPACE</div><h1>Application information</h1><p>Environment and integration status.</p></div></div>
    <section className="panel settings-panel"><div className="settings-row"><span className="settings-icon"><Server/></span><div><strong>EstateFlow AI API</strong><p>Configured endpoint: {import.meta.env.VITE_API_BASE_URL||"http://127.0.0.1:8000"}</p></div><span className={`connection-pill ${health.isSuccess?"online":"offline"}`}>{health.isLoading?"Checking…":health.isSuccess?"Connected":"Unavailable"}</span></div><div className="settings-row"><span className="settings-icon"><CheckCircle2/></span><div><strong>Frontend version</strong><p>0.1.0 · React + TypeScript + Vite</p></div></div><div className="settings-row"><span className="settings-icon"><ShieldAlert/></span><div><strong>Authentication</strong><p>Not implemented in the current backend. This is a demonstration workspace, not a secured multi-user session.</p></div></div></section>
  </div>;
}
