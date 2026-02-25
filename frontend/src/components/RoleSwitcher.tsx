import type { Role } from "../types";

interface Props {
  role: Role;
  setRole: (role: Role) => void;
}

const RoleSwitcher = ({ role, setRole }: Props) => {
  return (
    <div>
      <h3 className="text-lg font-semibold">Role</h3>
      <select className="border"
        value={role}
        onChange={(e) => setRole(e.target.value as Role)}
      >
        <option value="reporter">Reporter</option>
        <option value="resolver">Resolver</option>
        <option value="admin">Admin</option>
      </select>
    </div>
  );
};

export default RoleSwitcher;