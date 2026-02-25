import { useEffect, useState } from "react";
import API from "../api";
import type { Incident, Role } from "../types";
import IncidentCard from "./IncidentCard";

interface Props {
  role: Role;
}

const IncidentList = ({ role }: Props) => {
  const [incidents, setIncidents] = useState<Incident[]>([]);

  const fetchIncidents = async () => {
    const res = await API.get<Incident[]>("/incidents");
    console.log("Headers:", API.defaults.headers.common);
    setIncidents(res.data);
  };

  useEffect(() => {
  const load = async () => {
    await fetchIncidents();
  };
  load();
}, [role]);

  return (
    <div >
      <h3 className="text-lg font-semibold">Incidents</h3>
      {incidents.map((incident) => (
        <IncidentCard
          key={incident.id}
          incident={incident}
          refresh={fetchIncidents}
          role={role}
        />
      ))}
    </div>
  );
};

export default IncidentList;