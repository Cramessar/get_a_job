import { useCallback, useEffect, useState } from 'react';

// Loads a tab's data once, and runs later changes while tracking "busy" and the last error.
export function useServerData(loader) {
  const [data, setData] = useState(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  const run = useCallback(async (action, apply = setData) => {
    setBusy(true);
    setError('');
    try {
      const result = await action();
      apply(result);
      return result;
    } catch (problem) {
      setError(problem.message);
      return null;
    } finally {
      setBusy(false);
    }
  }, []);

  useEffect(() => { run(loader); }, [run, loader]);
  return { data, setData, error, busy, run };
}
