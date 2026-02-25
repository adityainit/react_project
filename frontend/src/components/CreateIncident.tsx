import { useState } from "react";
import API from "../api";

interface Props {
  refresh: () => void;
}

const CreateIncident = ({ refresh }: Props) => {
  const [title, setTitle] = useState<string>("");
  const [description, setDescription] = useState<string>("");
  const [severity, setSeverity] = useState<string>("HIGH");

  const handleSubmit = async () => {
    try {
      await API.post("/incidents", {
        title,
        description,
        severity,
      });
      refresh();
      setTitle("");
      setDescription("");
    } catch (err: any) {
      alert(err.response?.data?.detail || "Error");
    }
  };

  return (
    <div>
      <h3 className="text-lg font-semibold">Create Incident</h3>
      <div className="flex flex-col gap-3">
        <input
        className="border p-2 rounded-md"
        placeholder="Title"
        value={title}
        onChange={(e) => setTitle(e.target.value)}
      />
      <textarea className="border p-2 rounded-md"
        placeholder="Description"
        value={description}
        onChange={(e) => setDescription(e.target.value)}
      />
      <select
        className="border p-2 rounded-md"
        value={severity}
        onChange={(e) => setSeverity(e.target.value)}
      >
        <option>LOW</option>
        <option>MEDIUM</option>
        <option>HIGH</option>
        <option>CRITICAL</option>
      </select>
      <button className="border py-2 rounded-full cursor-pointer" onClick={handleSubmit}>Submit</button>
      </div>
    </div>
  );
};

export default CreateIncident;