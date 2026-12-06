
import { useEffect, useState } from "react";
import {
  Search,
  RefreshCw,
  ChevronLeft,
  ChevronRight,
  AlertTriangle,
  X,
  Eye,
  Activity,
} from "lucide-react";

import { getIncidents, getIncident } from "../services/api";

const PAGE_SIZE = 15;

const priorities = ["ALL", "HIGH", "MEDIUM", "REVIEW"];

const priorityStyles = {
  HIGH: "bg-red-500/10 text-red-400 border-red-500/20",
  MEDIUM: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  REVIEW: "bg-blue-500/10 text-blue-400 border-blue-500/20",
};

export default function Incidents() {
  const [incidents, setIncidents] = useState([]);
  const [selectedIncident, setSelectedIncident] = useState(null);
  const [search, setSearch] = useState("");
  const [priority, setPriority] = useState("ALL");
  const [page, setPage] = useState(0);
  const [total, setTotal] = useState(0);
  const [loading, setLoading] = useState(true);
  const [detailLoading, setDetailLoading] = useState(false);
  const [error, setError] = useState("");

  const fetchIncidents = async () => {
    try {
      setLoading(true);
      setError("");

      const params = {
        limit: PAGE_SIZE,
        offset: page * PAGE_SIZE,
      };

      if (priority !== "ALL") {
        params.priority = priority;
      }

      const result = await getIncidents(params);

      setIncidents(result.incidents || []);
      setTotal(result.total || 0);
    } catch (err) {
      console.error(err);
      setError("Unable to retrieve incidents from the backend.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, [page, priority]);

  const openIncident = async (candidateId) => {
    try {
      setDetailLoading(true);
      setSelectedIncident(null);

      const result = await getIncident(candidateId);
      setSelectedIncident(result);
    } catch (err) {
      console.error(err);
      setError("Unable to retrieve incident details.");
    } finally {
      setDetailLoading(false);
    }
  };

  const filteredIncidents = incidents.filter((incident) => {
    const query = search.toLowerCase();

    return (
      incident.candidate_id?.toLowerCase().includes(query) ||
      incident.component?.toLowerCase().includes(query) ||
      incident.sample_message?.toLowerCase().includes(query)
    );
  });

  const totalPages = Math.ceil(total / PAGE_SIZE);

  return (
    <div className="min-h-screen bg-[#090d18] p-5 text-slate-100 md:p-8">

      <div className="mb-8">
        <p className="text-sm text-slate-500">
          Workspace / Incident Management
        </p>

        <h1 className="mt-2 text-3xl font-bold">
          Incident Investigation
        </h1>

        <p className="mt-2 text-sm text-slate-400">
          Search, filter and investigate detected incident candidates.
        </p>
      </div>

      {/* Summary */}
      <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <Activity className="mb-3 text-indigo-400" size={22} />
          <p className="text-sm text-slate-400">Total Candidates</p>
          <h2 className="mt-2 text-2xl font-bold">{total.toLocaleString()}</h2>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <AlertTriangle className="mb-3 text-red-400" size={22} />
          <p className="text-sm text-slate-400">Current Priority Filter</p>
          <h2 className="mt-2 text-2xl font-bold">{priority}</h2>
        </div>

        <div className="rounded-xl border border-slate-800 bg-slate-900 p-5">
          <Eye className="mb-3 text-emerald-400" size={22} />
          <p className="text-sm text-slate-400">Displayed Records</p>
          <h2 className="mt-2 text-2xl font-bold">
            {filteredIncidents.length}
          </h2>
        </div>

      </div>

      {/* Search and filters */}
      <div className="mb-6 flex flex-col gap-4 rounded-xl border border-slate-800 bg-slate-900 p-5 lg:flex-row lg:items-center lg:justify-between">

        <div className="relative w-full lg:max-w-md">
          <Search
            className="absolute left-3 top-3 text-slate-500"
            size={18}
          />

          <input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search ID, component or log message..."
            className="w-full rounded-lg border border-slate-700 bg-slate-950 py-2.5 pl-10 pr-4 text-sm text-white outline-none focus:border-indigo-500"
          />
        </div>

        <div className="flex flex-wrap gap-2">
          {priorities.map((item) => (
            <button
              key={item}
              onClick={() => {
                setPriority(item);
                setPage(0);
              }}
              className={`rounded-lg border px-4 py-2 text-xs font-semibold transition ${
                priority === item
                  ? "border-indigo-500 bg-indigo-500/20 text-indigo-300"
                  : "border-slate-700 text-slate-400 hover:bg-slate-800"
              }`}
            >
              {item}
            </button>
          ))}

          <button
            onClick={fetchIncidents}
            disabled={loading}
            className="rounded-lg border border-slate-700 p-2 text-slate-400 hover:bg-slate-800"
          >
            <RefreshCw
              size={17}
              className={loading ? "animate-spin" : ""}
            />
          </button>
        </div>
      </div>

      {error && (
        <div className="mb-5 rounded-lg border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
          {error}
        </div>
      )}

      {/* Incident table */}
      <div className="overflow-hidden rounded-xl border border-slate-800 bg-slate-900">

        <div className="border-b border-slate-800 p-5">
          <h2 className="font-semibold">Investigation Candidates</h2>
          <p className="mt-1 text-xs text-slate-500">
            Select a candidate to inspect its evidence.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-sm">

            <thead className="bg-slate-950/60 text-xs uppercase text-slate-500">
              <tr>
                <th className="px-5 py-4">Candidate ID</th>
                <th className="px-5 py-4">Component</th>
                <th className="px-5 py-4">Priority</th>
                <th className="px-5 py-4">Logs</th>
                <th className="px-5 py-4">Anomaly</th>
                <th className="px-5 py-4">Action</th>
              </tr>
            </thead>

            <tbody className="divide-y divide-slate-800">

              {loading ? (
                <tr>
                  <td colSpan="6" className="p-10 text-center text-slate-500">
                    Loading investigation candidates...
                  </td>
                </tr>
              ) : filteredIncidents.length === 0 ? (
                <tr>
                  <td colSpan="6" className="p-10 text-center text-slate-500">
                    No matching candidates found.
                  </td>
                </tr>
              ) : (
                filteredIncidents.map((incident) => (
                  <tr
                    key={incident.candidate_id}
                    className="transition hover:bg-slate-800/40"
                  >
                    <td className="whitespace-nowrap px-5 py-4 font-semibold text-indigo-400">
                      {incident.candidate_id}
                    </td>

                    <td className="whitespace-nowrap px-5 py-4 text-slate-300">
                      {incident.component}
                    </td>

                    <td className="px-5 py-4">
                      <span
                        className={`rounded-md border px-2.5 py-1 text-xs font-semibold ${
                          priorityStyles[incident.priority] || ""
                        }`}
                      >
                        {incident.priority}
                      </span>
                    </td>

                    <td className="px-5 py-4 text-slate-300">
                      {incident.log_count}
                    </td>

                    <td className="px-5 py-4">
                      <span className={
                        incident.isolation_forest_flag
                          ? "text-red-400"
                          : "text-slate-500"
                      }>
                        {incident.isolation_forest_flag ? "Flagged" : "Not flagged"}
                      </span>
                    </td>

                    <td className="px-5 py-4">
                      <button
                        onClick={() => openIncident(incident.candidate_id)}
                        className="flex items-center gap-2 text-indigo-400 hover:text-indigo-300"
                      >
                        <Eye size={16} />
                        View
                      </button>
                    </td>
                  </tr>
                ))
              )}

            </tbody>
          </table>
        </div>

        {/* Pagination */}
        <div className="flex flex-wrap items-center justify-between gap-3 border-t border-slate-800 p-5">

          <p className="text-xs text-slate-500">
            Page {totalPages === 0 ? 0 : page + 1} of {totalPages}
            {" · "}
            {total.toLocaleString()} candidates
          </p>

          <div className="flex gap-2">
            <button
              disabled={page === 0 || loading}
              onClick={() => setPage((p) => Math.max(0, p - 1))}
              className="rounded-lg border border-slate-700 p-2 text-slate-300 disabled:opacity-30"
            >
              <ChevronLeft size={18} />
            </button>

            <button
              disabled={page + 1 >= totalPages || loading}
              onClick={() => setPage((p) => p + 1)}
              className="rounded-lg border border-slate-700 p-2 text-slate-300 disabled:opacity-30"
            >
              <ChevronRight size={18} />
            </button>
          </div>
        </div>

      </div>

      {/* Incident detail modal */}
      {(selectedIncident || detailLoading) && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4">

          <div className="max-h-[90vh] w-full max-w-3xl overflow-y-auto rounded-xl border border-slate-700 bg-[#101827] p-6">

            <div className="mb-6 flex items-center justify-between">
              <h2 className="text-xl font-bold">Incident Details</h2>

              <button
                onClick={() => setSelectedIncident(null)}
                className="rounded-lg p-2 text-slate-400 hover:bg-slate-800"
              >
                <X size={20} />
              </button>
            </div>

            {detailLoading ? (
              <p className="py-10 text-center text-slate-400">
                Retrieving incident details...
              </p>
            ) : selectedIncident && (
              <div className="space-y-5">

                <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                  {[
                    ["Candidate ID", selectedIncident.candidate_id],
                    ["Component", selectedIncident.component],
                    ["Priority", selectedIncident.priority],
                    ["Timestamp", selectedIncident.window_start],
                    ["VM ID", selectedIncident.vm_id],
                    ["Log Count", selectedIncident.log_count],
                    ["Warning Count", selectedIncident.warning_count],
                    ["Error Count", selectedIncident.error_count],
                    ["Critical Count", selectedIncident.critical_count],
                    ["Cluster ID", selectedIncident.cluster_id],
                  ].map(([label, value]) => (
                    <div
                      key={label}
                      className="rounded-lg border border-slate-700 bg-slate-900 p-4"
                    >
                      <p className="text-xs text-slate-500">{label}</p>
                      <p className="mt-2 break-words text-sm text-white">
                        {value ?? "Not available"}
                      </p>
                    </div>
                  ))}
                </div>

                <div className="rounded-lg border border-slate-700 bg-slate-900 p-4">
                  <h3 className="mb-3 text-sm font-semibold text-indigo-300">
                    Sample Log Message
                  </h3>
                  <p className="break-words text-sm leading-6 text-slate-300">
                    {selectedIncident.sample_message || "No sample message available."}
                  </p>
                </div>

                <div className="rounded-lg border border-slate-700 bg-slate-900 p-4">
                  <h3 className="mb-3 text-sm font-semibold text-indigo-300">
                    Anomaly Information
                  </h3>
                  <p className="text-sm text-slate-300">
                    Isolation Forest:{" "}
                    {selectedIncident.isolation_forest_flag
                      ? "Flagged"
                      : "Not flagged"}
                  </p>
                  <p className="mt-2 text-sm text-slate-300">
                    Anomaly score: {selectedIncident.anomaly_score ?? "N/A"}
                  </p>
                  <p className="mt-2 text-sm text-slate-300">
                    Evidence: {selectedIncident.evidence || "N/A"}
                  </p>
                </div>

                <div className="rounded-lg border border-amber-500/20 bg-amber-500/5 p-4 text-xs leading-5 text-amber-300">
                  This record is an investigation candidate. Its priority and anomaly flags do not establish a confirmed incident or root cause.
                </div>

              </div>
            )}

          </div>
        </div>
      )}

    </div>
  );
}
