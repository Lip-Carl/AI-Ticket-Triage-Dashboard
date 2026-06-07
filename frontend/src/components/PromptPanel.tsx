import { Save } from "lucide-react";
import { useEffect, useState } from "react";

import type { PromptConfig } from "../types";

type Props = {
  prompt: PromptConfig | null;
  saving: boolean;
  onSave: (payload: { version: string; template: string }) => Promise<void>;
};

export function PromptPanel({ prompt, saving, onSave }: Props) {
  const [version, setVersion] = useState("");
  const [template, setTemplate] = useState("");

  useEffect(() => {
    if (prompt) {
      setVersion(prompt.version);
      setTemplate(prompt.template);
    }
  }, [prompt]);

  return (
    <section className="ops-panel" aria-label="Prompt configuration">
      <div className="section-title">
        <h2>Prompt Config</h2>
      </div>
      <label className="field-block">
        Version
        <input data-testid="prompt-version" value={version} onChange={(event) => setVersion(event.target.value)} />
      </label>
      <label className="field-block">
        Template
        <textarea data-testid="prompt-template" value={template} rows={7} onChange={(event) => setTemplate(event.target.value)} />
      </label>
      <button
        className="secondary-button full-width"
        type="button"
        disabled={saving || version.trim().length === 0 || template.trim().length < 20}
        onClick={() => onSave({ version, template })}
      >
        <Save size={18} aria-hidden="true" />
        Save Prompt
      </button>
    </section>
  );
}
