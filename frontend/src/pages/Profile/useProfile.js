import { useMemo } from 'react';
import { addEntry, changeEntry, readProfile, removeEntry, saveFacts } from '../../api/profile.api.js';
import { useServerData } from '../../hooks/useServerData.js';

// Loads the profile and groups its boxes into sheets ("Contact", "Address", ...).
export function useProfile() {
  const { data, setData, error, busy, run } = useServerData(readProfile);

  const groups = useMemo(() => {
    const found = [];
    (data ? data.catalog : []).forEach((box) => {
      let group = found.find((entry) => entry.name === box.group);
      if (!group) { group = { name: box.group, boxes: [] }; found.push(group); }
      group.boxes.push(box);
    });
    return found;
  }, [data]);

  const setList = (list) => (entries) => setData((old) => ({ ...old, [list]: entries }));
  return {
    data, groups, error, busy,
    saveFacts: (facts) => run(() => saveFacts(facts), (saved) => setData((old) => ({ ...old, facts: saved }))),
    saveEntry: (list, values, id) => run(() => (id ? changeEntry(list, id, values) : addEntry(list, values)), setList(list)),
    deleteEntry: (list, id) => run(() => removeEntry(list, id), setList(list)),
  };
}
