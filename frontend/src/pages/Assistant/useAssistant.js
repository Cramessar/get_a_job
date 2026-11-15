import { useCallback, useEffect, useState } from 'react';
import { readAssistant, saveConnection, testConnection, useConnection } from '../../api/assistant.api.js';

// Loads the AI assistant connections and runs save, test and "use this one".
export function useAssistant() {
  const [summary, setSummary] = useState(null);
  const [busy, setBusy] = useState('');
  const [error, setError] = useState('');
  const [tests, setTests] = useState({}); // kind -> the result of its last test

  const run = useCallback(async (label, action) => {
    setBusy(label);
    setError('');
    try {
      return await action();
    } catch (problem) {
      setError(problem.message);
      return null;
    } finally {
      setBusy('');
    }
  }, []);

  useEffect(() => { run('load', async () => setSummary(await readAssistant())); }, [run]);

  const save = (kind, values) => run(kind, async () => { setSummary(await saveConnection(kind, values)); return true; });
  return {
    summary, busy, error, tests, save,
    // Saving first means the test always checks what is on screen.
    test: (kind, values) => run(kind, async () => {
      setSummary(await saveConnection(kind, values));
      const result = await testConnection(kind);
      setTests((old) => ({ ...old, [kind]: result }));
    }),
    use: (kind, values) => run(kind, async () => {
      await saveConnection(kind, values);
      setSummary(await useConnection(kind));
    }),
  };
}
