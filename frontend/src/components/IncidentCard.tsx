import API from "../api";
import type { Incident, Role } from "../types";

interface Props {
  incident: Incident;
  refresh: () => void;
  role: Role;
}

const IncidentCard = ({ incident, refresh, role }: Props) => {
  const updateStatus = async (status: string, notes = "") => {
    try {
      await API.patch(`/incidents/${incident.id}/status`, {
        status,
        resolution_notes: notes,
      });
      refresh();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error");
    }
  };

  const assign = async () => {
    try {
      await API.patch(
        `/incidents/${incident.id}/assign?resolver_id=resolver1`
      );
      refresh();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error");
    }
  };

  const close = async () => {
    try {
      await API.patch(`/incidents/${incident.id}/close`);
      refresh();
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error");
    }
  };

  return (
    <div className="rounded-lg" style={{ border: "1px solid gray", margin: 10, padding: 10 }}>
      <h4>{incident.title}</h4>
      <p>Status: {incident.status}</p>
      <p>Escalation Level: {incident.escalation_level}</p>
      <p>SLA: {new Date(incident.sla_deadline).toLocaleString()}</p>

      {role === "admin" && incident.status === "OPEN" && (
        <button onClick={assign}>Assign</button>
      )}

      {role === "resolver" && incident.status === "ASSIGNED" && (
        <button onClick={() => updateStatus("IN_PROGRESS")}>
          Start Work
        </button>
      )}

      {role === "resolver" && incident.status === "IN_PROGRESS" && (
        <button
          onClick={() =>
            updateStatus("RESOLVED", "Issue resolved successfully")
          }
        >
          Resolve
        </button>
      )}

      {role === "admin" && incident.status === "RESOLVED" && (
        <button onClick={close}>Close</button>
      )}
    </div>
  );
};

export default IncidentCard;