/**
 * Google Forms version of fieldwork-instrument-copy.docx.
 * Paste this file into Code.gs at script.google.com and run createHallMatchForm.
 * Each run creates a new, unpublished draft. Open the edit link in the execution
 * log and use Preview to try each role. Keep the edit link private.
 */
function createHallMatchForm() {
  const form = FormApp.create('HallMatch | How hall beds are allocated', false);
  form.setDescription(
    'Kihumuro Main Campus · Gents’ and Ladies’ halls · MUST\n\n' +
    'How does a bed go from becoming available to someone moving in? ' +
    'Your experience will help a Software Engineering student design and test HallMatch using synthetic student records.'
  );
  form.setCollectEmail(false);
  form.setLimitOneResponsePerUser(false);
  form.setAllowResponseEdits(false);
  form.setPublishingSummary(false);
  form.setShuffleQuestions(false);
  form.setProgressBar(true);
  form.setShowLinkToRespondAgain(true);
  form.setConfirmationMessage('Thank you for your time.');
  const submit = FormApp.PageNavigationType.SUBMIT;

  form.addSectionHeaderItem().setTitle('Taking part').setHelpText(
    'Taking part is voluntary. You can skip the research questions or stop at any time. ' +
    'Please leave out names, contacts, room numbers and personal sponsorship or disability details. ' +
    'A role in a small hall can be recognisable. Responses are kept private and removed or anonymised after submission.'
  );
  const consent = form.addMultipleChoiceItem().setTitle('Do you agree to take part?').setRequired(true);

  const roles = form.addPageBreakItem().setTitle('Your hall and role')
    .setHelpText('Think of one hall and one academic year throughout. Give any counts in the optional figures section so you can choose how they are used.');
  form.addMultipleChoiceItem().setTitle('Which hall do your answers describe?')
    .setChoiceValues(['Gents’ hall', 'Ladies’ hall']).setRequired(true);
  form.addTextItem().setTitle('Academic year for this hall').setHelpText('For example, 2025/2026.').setRequired(true);
  const role = form.addMultipleChoiceItem().setTitle('Which role best describes the work you are answering about?')
    .setHelpText('Choose the duties you personally carry out. You can also contribute figures alone.').setRequired(true);

  const custodian = form.addPageBreakItem().setTitle('Managing hall places')
    .setHelpText('Think of a typical round in your hall. A few words per answer are enough. You can give counts later.');
  form.addSectionHeaderItem().setTitle('Applications and decisions');
  addDecisionQuestions_(form);
  form.addSectionHeaderItem().setTitle('Occupancy and tenancy');
  addOccupancyQuestions_(form);
  form.addTextItem().setTitle('Is there a tenancy agreement? If so, how long does it last and may the researcher see a blank copy?')
    .setHelpText('A brief description is enough. Please keep completed agreements private.');

  const decisions = form.addPageBreakItem().setTitle('Making allocation decisions')
    .setHelpText('Describe the applications and offers you handle. You can give counts later.');
  addDecisionQuestions_(form);

  const referrals = form.addPageBreakItem().setTitle('Helping applicants find a place')
    .setHelpText('Answer from your own contact with applicants. A few words are enough.');
  form.addTextItem().setTitle('Where and when do you direct students to apply? Is this annual or each semester?');
  form.addTextItem().setTitle('What priority rule, if any, are you asked to pass on to applicants?');
  form.addTextItem().setTitle('For placements you helped arrange, what reasons, if any, were given for a change in the usual order?');

  const occupancy = form.addPageBreakItem().setTitle('Recording beds and residents')
    .setHelpText('Describe the checks or records you work with in this hall.');
  addOccupancyQuestions_(form);

  const experience = form.addPageBreakItem().setTitle('Your experience');
  // A break controls the exit from the section BEFORE it. Jump over the other roles.
  [decisions, referrals, occupancy].forEach(function (nextBreak) {
    nextBreak.setGoToPage(experience);
  });
  form.addMultipleChoiceItem().setTitle('How comfortable are you with the part of bed allocation you handle?')
    .setChoiceValues(['Very uncomfortable', 'Uncomfortable', 'Neither comfortable nor uncomfortable', 'Comfortable', 'Very comfortable']);
  form.addTextItem().setTitle('What change, if any, would help you most in this work?')
    .setHelpText('This could be something to automate or a change to the current process.');

  const figures = form.addPageBreakItem().setTitle('Figures you can share')
    .setHelpText('Continue with figures only if you may share them. You will choose how they can be used before you submit.');
  const records = form.addMultipleChoiceItem().setTitle('Which counts can you share from your register or direct experience?')
    .setHelpText('Use the same hall and academic year throughout. If a record covers one semester, name it with the source.').setRequired(true);

  const stock = form.addPageBreakItem().setTitle('Rooms, beds and occupancy').setHelpText(figureInstructions_());
  [
    'Rooms in the hall',
    'Beds per room, by room type',
    'Total beds, including unusable beds',
    'Usable beds on the inventory date (include the date)',
    'Beds kept by returning residents at the start of the year',
    'Usable beds empty at the start of the year',
    'Final-year residents who vacated a bed that year'
  ].forEach(function (title) {
    form.addTextItem().setTitle(title);
  });
  const more = form.addMultipleChoiceItem().setTitle('Do you also have allocation figures for this hall?').setRequired(true);

  const offers = form.addPageBreakItem().setTitle('Applications, placements and offers').setHelpText(figureInstructions_());
  form.addTextItem().setTitle('Students who applied for a bed in this hall');
  form.addTextItem().setTitle('First-year students who received a bed');
  form.addTextItem().setTitle('Placements through the custodian, the Guild or the Dean')
    .setHelpText('Label each channel you can account for. Leave the others out.');
  form.addTextItem().setTitle('Of the placements you can account for, how many departed from the usual order?');
  form.addSectionHeaderItem().setTitle('One round of offers')
    .setHelpText('Use the same round for the next three counts. Give its deadline with the first count you enter.');
  form.addTextItem().setTitle('Bed offers due by the deadline in this round');
  form.addTextItem().setTitle('Of those offers, how many were unclaimed at the deadline?');
  form.addTextItem().setTitle('Of those unclaimed beds, how many were later filled?');
  form.addTextItem().setTitle('What share of students offered a bed never took it up?')
    .setHelpText('Skip this if the deadline counts above already give that share. If you know a different final share, give the period it covers.');

  const ownCounts = form.addPageBreakItem().setTitle('Placements through your role').setHelpText(figureInstructions_());
  form.addTextItem().setTitle('Roughly how many placements came through your role?')
    .setHelpText('Include the channel with your count, for example the Guild or the Dean’s office.');
  form.addTextItem().setTitle('Of those placements, how many departed from the usual order?');

  const permission = form.addPageBreakItem().setTitle('Use of your figures');
  ownCounts.setGoToPage(permission); // Go here after the offers section as well.
  form.addMultipleChoiceItem().setTitle('How may the figures you share be used?')
    .setChoiceValues(['Private project analysis only', 'Aggregate figures may also appear in the assessed report'])
    .setRequired(true);
  const intakePermission = form.addPageBreakItem().setTitle('University admissions')
    .setHelpText('This figure covers the whole university in one academic year.');
  intakePermission.setGoToPage(submit); // End the preceding hall questionnaire.
  const intakeAccess = form.addMultipleChoiceItem().setTitle('May you share the university intake figure?').setRequired(true);
  const intake = form.addPageBreakItem().setTitle('University intake').setHelpText(figureInstructions_());
  form.addTextItem().setTitle('Academic year for the admissions figure').setHelpText('For example, 2025/2026.').setRequired(true);
  form.addTextItem().setTitle('New students admitted to the university that academic year');

  consent.setChoices([
    consent.createChoice('Yes, I agree to answer about one hall', roles),
    consent.createChoice('Yes, I agree to answer about university-wide admissions only', intakePermission),
    consent.createChoice('No, I do not agree', submit),
    consent.createChoice('This is outside my role', submit)
  ]);
  role.setChoices([
    role.createChoice('Custodian overseeing allocation and occupancy', custodian),
    role.createChoice('GRC or Guild representative helping or referring applicants', referrals),
    role.createChoice('Dean of Students’ office handling referrals', referrals),
    role.createChoice('Dean of Students’ office making allocation decisions', decisions),
    role.createChoice('Hall staff handling applications and deciding offers', decisions),
    role.createChoice('Hall staff recording occupancy, arrivals or departures', occupancy),
    role.createChoice('Other role helping or referring applicants', referrals),
    role.createChoice('I can provide hall figures only', figures),
    role.createChoice('None of these roles / prefer to finish', submit)
  ]);
  records.setChoices([
    records.createChoice('Rooms, beds and occupancy (you can add allocation figures afterwards)', stock),
    records.createChoice('Applications, placements and bed offers', offers),
    records.createChoice('Only placements through my role', ownCounts),
    records.createChoice('I need to check with the office that holds the records first', submit),
    records.createChoice('No figures to share', submit)
  ]);
  more.setChoices([
    more.createChoice('Yes, applications and offers', offers),
    more.createChoice('Only placements through my role', ownCounts),
    more.createChoice('No further figures', permission)
  ]);
  intakeAccess.setChoices([
    intakeAccess.createChoice('Yes, for private project analysis only', intake),
    intakeAccess.createChoice('Yes, the aggregate may also appear in the assessed report', intake),
    intakeAccess.createChoice('I need to check with the office first', submit),
    intakeAccess.createChoice('No / prefer to finish', submit)
  ]);
  Logger.log('Edit and preview your draft: ' + form.getEditUrl());
  Logger.log('Respondent link (works once published): ' + form.getPublishedUrl());
}

// Word questions 9, 4, 10, 3 (reasons), 13, 2 (next offer) and 7/11 (retention).
function addDecisionQuestions_(form) {
  form.addTextItem().setTitle('Where and when do students apply? Is allocation annual or each semester?');
  form.addTextItem().setTitle('Is there a written rule for who gets a bed first? Does the order change in practice?');
  form.addTextItem().setTitle('If two applicants qualify for the last bed, which rule comes first and what breaks a tie?');
  form.addTextItem().setTitle('When a placement departs from the usual order, what are the general reasons?');
  form.addTextItem().setTitle('What needs or preferences affect which bed a student gets?')
    .setHelpText('Describe the general rule. Leave out individual cases.');
  form.addTextItem().setTitle('If an offer is not taken up, who gets the bed next and by when?');
  form.addTextItem().setTitle('After first year, who can keep their bed until they finish, and who must reapply each year?');
}

// Word questions 5, 6 and 12.
function addOccupancyQuestions_(form) {
  form.addTextItem().setTitle('Who confirms a bed is free, and how do they check?');
  form.addTextItem().setTitle('What confirms that a student has moved in?');
  form.addTextItem().setTitle('How do you know when a resident is due to leave and when they have actually left?');
}

function figureInstructions_() {
  return 'Enter a count or range. With your first count on this page, give the basis and source ' +
    '(e.g. “R, register” for a record or “E, own experience” for an estimate). ' +
    'Give them again only when they change. Write U for unknown or skip the item. Use zero only for a known zero.';
}

/**
 * After submission, set the ID from the draft’s edit link and run this only
 * when ready to erase all responses in the form. Manage any exports separately.
 */
function deleteAllResponses() {
  const formId = 'PASTE_FORM_ID_HERE';
  if (formId === 'PASTE_FORM_ID_HERE') throw new Error('Set the form ID before deleting responses.');
  FormApp.openById(formId).deleteAllResponses();
}
