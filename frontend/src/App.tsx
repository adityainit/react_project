import { useState, useEffect } from "react";
import RoleSwitcher from "./components/RoleSwitcher";
import CreateIncident from "./components/CreateIncident";
import IncidentList from "./components/IncidentList";
import { setHeaders } from "./api";
import type { Role } from "./types";

function App() {
  const [role, setRole] = useState<Role>("reporter");

  useEffect(() => {
    setHeaders(role, role + "1");
  }, [role]);

  return (
    <div className="r flex justify-center items-center pt-10">
      <div className="border flex flex-col gap-5 p-10 rounded-lg shadow-md">
      <h2 className="text-3xl font-semibold">Incident Escalation System</h2>
      <RoleSwitcher role={role} setRole={setRole} />

      {role === "reporter" && (
        <CreateIncident refresh={() => window.location.reload()} />
      )}

      <IncidentList role={role} />
    </div>
    </div>
  );
}

export default App;