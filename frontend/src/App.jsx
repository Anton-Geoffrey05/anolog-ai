
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import RCAReports from "./pages/RCAReports";
import Dashboard from "./pages/Dashboard";
import Incidents from "./pages/Incidents";

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/incidents" element={<Incidents />} />
        <Route path="/reports" element={<RCAReports />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
