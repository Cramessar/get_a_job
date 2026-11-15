import { readAnswers } from '../../api/answers.api.js';
import { readDocuments } from '../../api/documents.api.js';
import { readProfile } from '../../api/profile.api.js';
import { readSetup, saveSetup } from '../../api/setup.api.js';
import { useServerData } from '../../hooks/useServerData.js';
import { STEPS } from './setupSteps.js';

async function loadSetup() {
  const [setup, profile, documents, answers] = await Promise.all([readSetup(), readProfile(), readDocuments(), readAnswers()]);
  return { setup, profile, documents, answers };
}

export function useSetup() {
  const state = useServerData(loadSetup);
  const mutate = (action) => state.run(async () => { await action(); return loadSetup(); });
  const move = (step) => mutate(() => saveSetup({ current_step: step }));
  const advance = (status = 'reviewed', action) => mutate(async () => {
    if (action) await action();
    const current = state.data.setup.current_step;
    const index = STEPS.findIndex((step) => step.key === current);
    await saveSetup({ current_step: STEPS[Math.min(index + 1, STEPS.length - 1)].key, reviewed_step: current, status });
  });
  return { ...state, mutate, move, advance, refresh: () => state.run(loadSetup) };
}
