import type { DemoRole } from "../types";

type Props = {
  role: DemoRole;
  onChange: (role: DemoRole) => void;
};

const roles: DemoRole[] = ["Reviewer", "Manager", "Admin"];

export function RoleSwitcher({ role, onChange }: Props) {
  return (
    <div className="role-switcher" aria-label="Demo role">
      {roles.map((item) => (
        <button
          className={item === role ? "active" : ""}
          key={item}
          type="button"
          title={`${item} permissions`}
          onClick={() => onChange(item)}
        >
          {item}
        </button>
      ))}
    </div>
  );
}
