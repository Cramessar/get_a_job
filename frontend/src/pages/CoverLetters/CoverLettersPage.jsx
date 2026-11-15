import Banner from '../../components/feedback/Banner.jsx';
import PageHeader from '../../components/layout/PageHeader.jsx';
import LetterNotes from './components/LetterNotes.jsx';
import LetterSheet from './components/LetterSheet.jsx';
import PostingSheet from './components/PostingSheet.jsx';
import SkillSheet from './components/SkillSheet.jsx';
import { useCoverLetter } from './useCoverLetter.js';

export default function CoverLettersPage() {
  const letters = useCoverLetter();
  const { skill, current } = letters;
  const result = current && current.letter ? current.letter.result : null;
  return (
    <>
      <PageHeader title="Cover letters">
        Write a letter for one job posting using your writing skill, your résumé and the posting itself. You read
        and edit the letter here; nothing is sent to an employer.
      </PageHeader>
      <div className="gj-stack">
        <Banner kind="warn">{letters.error}</Banner>
        <Banner>{letters.message}</Banner>
        {skill && <SkillSheet letters={letters} />}
        {skill && skill.loaded && <PostingSheet key={`${letters.applicationId}-${current ? current.application.updated_at : ''}`} letters={letters} />}
        {result && result.letter && <LetterSheet key={`${current.letter.id}-${current.letter.updated_at}`} saved={current.letter} letters={letters} />}
        {result && <LetterNotes result={result} />}
      </div>
    </>
  );
}
