
import { useState } from "react";
import {
  BrainCircuit,
  FileSearch,
  RefreshCw,
  ShieldAlert,
  CheckCircle2,
  AlertTriangle,
  BookOpen,
} from "lucide-react";

import { getRCAReport } from "../services/api";

const findings = [
  {
    id: "201705160319_NOVA_IMAGE_DISK_FAILURE",
    title: "Nova Image-Cache Disk Failure",
    component: "nova.virt.libvirt.imagecache",
    description: "Disk image inspection failure during Nova image-cache verification.",
    confidence: "MEDIUM",
  },
  {
    id: "201705160625_IDENTITY_TOKEN_VALIDATION_FAILURE",
    title: "Identity Token Validation Failure",
    component: "keystonemiddleware.auth_token",
    description: "Identity service returned HTTP 503 during token validation.",
    confidence: "HIGH",
  },
];

export default function RCAReports() {
  const [selectedFinding, setSelectedFinding] = useState(findings[0]);
  const [reportData, setReportData] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const generateReport = async () => {
    try {
      setLoading(true);
      setError("");
      setReportData(null);

      const result = await getRCAReport(selectedFinding.id);
      setReportData(result);
    } catch (err) {
      console.error(err);
      setError("Unable to generate the investigation report.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-[#090d18] p-5 text-slate-100 md:p-8">

      <header className="mb-8">
        <p className="text-sm text-slate-500">
          Workspace / Root Cause Analysis
        </p>

        <h1 className="mt-2 text-3xl font-bold">
          RCA Investigation Reports
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Generate evidence-grounded reports using the OpsSage AI RAG pipeline.
        </p>
      </header>

      {/* Finding selection */}
      <section className="rounded-xl border border-slate-800 bg-slate-900 p-6">

        <div className="mb-5 flex items-center gap-3">
          <div className="rounded-lg bg-indigo-500/10 p-3 text-indigo-400">
            <BrainCircuit size={24} />
          </div>

          <div>
            <h2 className="font-semibold">Select an Investigation Finding</h2>
            <p className="mt-1 text-xs text-slate-500">
              Choose a finding to generate its investigation report.
            </p>
          </div>
        </div>

        <div className="grid gap-4 md:grid-cols-2">
          {findings.map((finding) => (
            <button
              key={finding.id}
              onClick={() => {
                setSelectedFinding(finding);
                setReportData(null);
                setError("");
              }}
              className={`rounded-xl border p-5 text-left transition ${
                selectedFinding.id === finding.id
                  ? "border-indigo-500 bg-indigo-500/10"
                  : "border-slate-700 bg-slate-950 hover:border-slate-500"
              }`}
            >
              <div className="flex items-center justify-between gap-2">
                <span className="text-sm font-semibold text-white">
                  {finding.title}
                </span>

                {selectedFinding.id === finding.id && (
                  <CheckCircle2 className="shrink-0 text-indigo-400" size={19} />
                )}
              </div>

              <p className="mt-3 text-xs leading-5 text-slate-400">
                {finding.description}
              </p>

              <p className="mt-3 break-all text-xs text-slate-500">
                {finding.id}
              </p>

              <div className="mt-4">
                <span className="rounded-md border border-slate-700 px-2 py-1 text-xs text-slate-300">
                  {finding.component}
                </span>
              </div>
            </button>
          ))}
        </div>

        <button
          onClick={generateReport}
          disabled={loading}
          className="mt-6 flex items-center gap-2 rounded-lg bg-indigo-600 px-5 py-3 text-sm font-semibold text-white transition hover:bg-indigo-500 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {loading ? (
            <RefreshCw size={17} className="animate-spin" />
          ) : (
            <FileSearch size={17} />
          )}

          {loading ? "Generating Report..." : "Generate RCA Report"}
        </button>

      </section>

      {error && (
        <div className="mt-6 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
          {error}
        </div>
      )}

      {/* Generated report */}
      {reportData && (
        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-slate-900">

          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-6">
            <div>
              <h2 className="text-lg font-bold">
                Investigation Report
              </h2>

              <p className="mt-1 break-all text-xs text-slate-500">
                {reportData.finding_id}
              </p>
            </div>

            <span className="rounded-lg border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs font-semibold text-amber-400">
              {reportData.assessment_status}
            </span>
          </div>

          <div className="grid gap-4 border-b border-slate-800 p-6 sm:grid-cols-3">

            <div className="rounded-lg bg-slate-950 p-4">
              <p className="text-xs text-slate-500">Provider</p>
              <p className="mt-2 text-sm font-semibold text-indigo-400">
                {reportData.provider}
              </p>
            </div>

            <div className="rounded-lg bg-slate-950 p-4">
              <p className="text-xs text-slate-500">Retrieved Knowledge Chunks</p>
              <p className="mt-2 text-xl font-bold">
                {reportData.retrieved_chunks}
              </p>
            </div>

            <div className="rounded-lg bg-slate-950 p-4">
              <p className="text-xs text-slate-500">Assessment</p>
              <p className="mt-2 text-sm font-semibold text-amber-400">
                Requires Review
              </p>
            </div>

          </div>

          <div className="p-6">
            <div className="mb-4 flex items-center gap-2">
              <BookOpen className="text-indigo-400" size={20} />
              <h3 className="font-semibold">Root Cause Analysis</h3>
            </div>

            <pre className="whitespace-pre-wrap break-words rounded-xl border border-slate-800 bg-slate-950 p-5 font-sans text-sm leading-7 text-slate-300">
              {reportData.report}
            </pre>
          </div>

          <div className="flex gap-3 border-t border-amber-500/20 bg-amber-500/5 p-5">
            <AlertTriangle className="shrink-0 text-amber-400" size={20} />

            <p className="text-xs leading-6 text-amber-300">
              This report contains probable causes generated from available
              evidence and knowledge-base references. It is not a confirmed
              diagnosis. Operator verification is required before taking
              corrective action.
            </p>
          </div>

        </section>
      )}

      {!reportData && !loading && (
        <div className="mt-8 rounded-xl border border-dashed border-slate-700 p-10 text-center">
          <ShieldAlert className="mx-auto mb-4 text-slate-500" size={32} />

          <h3 className="font-semibold text-slate-300">
            No report generated yet
          </h3>

          <p className="mt-2 text-sm text-slate-500">
            Select an investigation finding and generate its RCA report.
          </p>
        </div>
      )}

    </div>
  );
}
