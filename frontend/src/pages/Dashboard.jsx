import { Link } from "react-router-dom";
import { useEffect, useState } from "react";
import {
  Activity,
  AlertTriangle,
  Bell,
  BrainCircuit,
  CheckCircle2,
  ChevronRight,
  Clock3,
  LayoutDashboard,
  RefreshCw,
  Search,
  Server,
  ShieldAlert,
  Zap,
} from "lucide-react";

import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";

import { getIncidents } from "../services/api";

const priorityStyles = {
  HIGH: "bg-red-500/10 text-red-400 border-red-500/20",
  MEDIUM: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  REVIEW: "bg-blue-500/10 text-blue-400 border-blue-500/20",
};

function StatCard({ title, value, subtitle, icon: Icon, color }) {
  return (
    <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-5">
      <div className="flex items-center justify-between">
        <p className="text-sm text-slate-400">{title}</p>
        <div className={`rounded-lg p-2 ${color}`}>
          <Icon size={20} />
        </div>
      </div>

      <h2 className="mt-4 text-3xl font-bold text-white">{value}</h2>
      <p className="mt-2 text-xs text-slate-500">{subtitle}</p>
    </div>
  );
}

export default function Dashboard() {
  const [incidents, setIncidents] = useState([]);
  const [statistics, setStatistics] = useState({
    total: 0,
    high: 0,
    medium: 0,
    review: 0,
  });

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const fetchDashboardData = async () => {
    try {
      setLoading(true);
      setError("");

      const [allData, highData, mediumData, reviewData] =
        await Promise.all([
          getIncidents({ limit: 10 }),
          getIncidents({ limit: 1, priority: "HIGH" }),
          getIncidents({ limit: 1, priority: "MEDIUM" }),
          getIncidents({ limit: 1, priority: "REVIEW" }),
        ]);

      setIncidents(allData.incidents || []);

      setStatistics({
        total: allData.total || 0,
        high: highData.total || 0,
        medium: mediumData.total || 0,
        review: reviewData.total || 0,
      });
    } catch (err) {
      console.error("Dashboard loading error:", err);
      setError(
        "Unable to connect to OpsSage AI backend. Check whether FastAPI is running."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const chartData = [
    { name: "High", count: statistics.high },
    { name: "Medium", count: statistics.medium },
    { name: "Review", count: statistics.review },
  ];

  return (
    <div className="flex min-h-screen bg-[#090d18] text-slate-100">

      {/* Sidebar */}
      <aside className="hidden w-64 shrink-0 border-r border-slate-800 bg-[#0d1321] p-6 lg:flex lg:flex-col">

        <div className="flex items-center gap-3">
          <div className="rounded-xl bg-indigo-600 p-2">
            <BrainCircuit size={25} />
          </div>

          <div>
            <h1 className="text-lg font-bold">OpsSage AI</h1>
            <p className="text-xs text-slate-500">Incident Intelligence</p>
          </div>
        </div>

        <div className="mt-10">
          <p className="mb-4 text-xs font-semibold uppercase tracking-widest text-slate-500">
            Workspace
          </p>

          <nav className="space-y-2">

            <Link
            to="/"
            className="flex items-center gap-3 rounded-lg bg-indigo-500/15 px-4 py-3 text-sm font-medium text-indigo-400"
            >
            <LayoutDashboard size={18} />
            Overview
            </Link>

            <Link
            to="/incidents"
            className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-400 hover:bg-slate-800 hover:text-white"
            >
            <AlertTriangle size={18} />
            Incidents
            </Link>

            <Link
                to="/reports"
                className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-400 transition hover:bg-slate-800 hover:text-white"
            >
                <ShieldAlert size={18} />
                RCA Reports
            </Link>

            <div className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-500">
            <Server size={18} />
            System Monitoring
            </div>


            <div className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-400">
              <AlertTriangle size={18} />
              Incidents
            </div>

            <div className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-400">
              <ShieldAlert size={18} />
              RCA Reports
            </div>

            <div className="flex items-center gap-3 rounded-lg px-4 py-3 text-sm text-slate-400">
              <Server size={18} />
              System Monitoring
            </div>
          </nav>
        </div>

        <div className="mt-auto rounded-xl border border-slate-800 bg-slate-900 p-4">
          <div className="flex items-center gap-2 text-sm text-emerald-400">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            API Connected
          </div>
          <p className="mt-2 text-xs text-slate-500">
            OpsSage AI monitoring workspace
          </p>
        </div>
      </aside>

      {/* Main content */}
      <main className="min-w-0 flex-1 p-5 md:p-8">

        {/* Header */}
        <header className="mb-8 flex flex-wrap items-center justify-between gap-4">

          <div>
            <p className="text-sm text-slate-500">
              Workspace / Overview
            </p>

            <h1 className="mt-2 text-2xl font-bold md:text-3xl">
              Operations Dashboard
            </h1>

            <p className="mt-2 text-sm text-slate-400">
              Monitor incidents, anomalies and investigation priorities.
            </p>
          </div>

          <div className="flex items-center gap-3">
            <button
              onClick={fetchDashboardData}
              disabled={loading}
              className="flex items-center gap-2 rounded-lg border border-slate-700 px-4 py-2 text-sm text-slate-300 transition hover:bg-slate-800 disabled:opacity-50"
            >
              <RefreshCw
                size={16}
                className={loading ? "animate-spin" : ""}
              />
              Refresh
            </button>

            <button className="rounded-lg border border-slate-700 p-2.5 text-slate-400">
              <Bell size={19} />
            </button>
          </div>
        </header>

        {/* Error message */}
        {error && (
          <div className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 p-4 text-sm text-red-400">
            {error}
          </div>
        )}

        {/* Statistics */}
        <section className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">

          <StatCard
            title="Investigation Candidates"
            value={loading ? "..." : statistics.total.toLocaleString()}
            subtitle="Total candidates identified"
            icon={Activity}
            color="bg-indigo-500/10 text-indigo-400"
          />

          <StatCard
            title="High Priority"
            value={loading ? "..." : statistics.high.toLocaleString()}
            subtitle="Require closer investigation"
            icon={ShieldAlert}
            color="bg-red-500/10 text-red-400"
          />

          <StatCard
            title="Medium Priority"
            value={loading ? "..." : statistics.medium.toLocaleString()}
            subtitle="Moderate investigation priority"
            icon={Zap}
            color="bg-amber-500/10 text-amber-400"
          />

          <StatCard
            title="Review Queue"
            value={loading ? "..." : statistics.review.toLocaleString()}
            subtitle="Require manual review"
            icon={Clock3}
            color="bg-blue-500/10 text-blue-400"
          />

        </section>

        {/* Charts */}
        <section className="mt-8 grid grid-cols-1 gap-6 xl:grid-cols-3">

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6 xl:col-span-2">

            <div className="mb-6">
              <h2 className="font-semibold">Priority Distribution</h2>
              <p className="mt-1 text-xs text-slate-500">
                Investigation candidates grouped by assigned priority
              </p>
            </div>

            <div className="h-72">
              {!loading && (
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={chartData}>
                    <CartesianGrid
                      strokeDasharray="3 3"
                      stroke="#263247"
                      vertical={false}
                    />

                    <XAxis
                      dataKey="name"
                      stroke="#94a3b8"
                      tickLine={false}
                    />

                    <YAxis
                      stroke="#94a3b8"
                      tickLine={false}
                      axisLine={false}
                    />

                    <Tooltip
                      contentStyle={{
                        backgroundColor: "#111827",
                        border: "1px solid #334155",
                        borderRadius: "10px",
                        color: "#fff",
                      }}
                    />

                    <Bar
                      dataKey="count"
                      fill="#818cf8"
                      radius={[6, 6, 0, 0]}
                      barSize={55}
                    />
                  </BarChart>
                </ResponsiveContainer>
              )}
            </div>
          </div>

          <div className="rounded-xl border border-slate-800 bg-slate-900/70 p-6">

            <h2 className="font-semibold">Platform Status</h2>
            <p className="mt-1 text-xs text-slate-500">
              Application overview
            </p>

            <div className="mt-7 space-y-6">

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <Activity className="text-emerald-400" size={20} />
                  <span className="text-sm text-slate-300">Incident API</span>
                </div>
                <span className="text-xs text-emerald-400">Connected</span>
              </div>

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <BrainCircuit className="text-indigo-400" size={20} />
                  <span className="text-sm text-slate-300">ML Pipeline</span>
                </div>
                <span className="text-xs text-slate-400">Implemented</span>
              </div>

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <ShieldAlert className="text-amber-400" size={20} />
                  <span className="text-sm text-slate-300">RCA Engine</span>
                </div>
                <span className="text-xs text-slate-400">Implemented</span>
              </div>

              <div className="flex items-center justify-between">
                <div className="flex items-center gap-3">
                  <CheckCircle2 className="text-emerald-400" size={20} />
                  <span className="text-sm text-slate-300">RAG Pipeline</span>
                </div>
                <span className="text-xs text-slate-400">Implemented</span>
              </div>

            </div>
          </div>
        </section>

        {/* Recent incidents */}
        <section className="mt-8 overflow-hidden rounded-xl border border-slate-800 bg-slate-900/70">

          <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 p-6">

            <div>
              <h2 className="font-semibold">Recent Investigation Candidates</h2>
              <p className="mt-1 text-xs text-slate-500">
                Latest records returned by the incident API
              </p>
            </div>

            <button
              onClick={fetchDashboardData}
              className="flex items-center gap-2 text-sm text-indigo-400 hover:text-indigo-300"
            >
              Refresh data
              <ChevronRight size={16} />
            </button>
          </div>

          <div className="overflow-x-auto">

            <table className="w-full text-left text-sm">

              <thead className="bg-slate-950/50 text-xs uppercase text-slate-500">
                <tr>
                  <th className="px-6 py-4">Candidate ID</th>
                  <th className="px-6 py-4">Component</th>
                  <th className="px-6 py-4">Timestamp</th>
                  <th className="px-6 py-4">Priority</th>
                  <th className="px-6 py-4">Log Count</th>
                  <th className="px-6 py-4">Status</th>
                </tr>
              </thead>

              <tbody className="divide-y divide-slate-800">

                {loading ? (
                  <tr>
                    <td colSpan="6" className="px-6 py-10 text-center text-slate-500">
                      Loading incident data...
                    </td>
                  </tr>
                ) : incidents.length === 0 ? (
                  <tr>
                    <td colSpan="6" className="px-6 py-10 text-center text-slate-500">
                      No investigation candidates available.
                    </td>
                  </tr>
                ) : (
                  incidents.map((incident) => (
                    <tr
                      key={incident.candidate_id}
                      className="transition hover:bg-slate-800/40"
                    >
                      <td className="whitespace-nowrap px-6 py-4 font-medium text-indigo-400">
                        {incident.candidate_id}
                      </td>

                      <td className="whitespace-nowrap px-6 py-4 text-slate-300">
                        {incident.component}
                      </td>

                      <td className="whitespace-nowrap px-6 py-4 text-slate-400">
                        {incident.window_start}
                      </td>

                      <td className="px-6 py-4">
                        <span
                          className={`rounded-md border px-2.5 py-1 text-xs font-semibold ${
                            priorityStyles[incident.priority] ||
                            "border-slate-700 text-slate-400"
                          }`}
                        >
                          {incident.priority}
                        </span>
                      </td>

                      <td className="px-6 py-4 text-slate-300">
                        {incident.log_count}
                      </td>

                      <td className="whitespace-nowrap px-6 py-4 text-xs text-slate-400">
                        {incident.candidate_status}
                      </td>
                    </tr>
                  ))
                )}

              </tbody>
            </table>
          </div>
        </section>

        <footer className="mt-8 text-center text-xs text-slate-600">
          OpsSage AI · Intelligent IT Incident Detection and Investigation
        </footer>

      </main>
    </div>
  );
}
