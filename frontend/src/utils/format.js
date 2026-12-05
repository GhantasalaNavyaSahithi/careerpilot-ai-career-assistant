export const fmtDate = (iso) =>
  iso ? new Date(iso).toLocaleDateString(undefined, { day: 'numeric', month: 'short', year: 'numeric' }) : ''

export const JOB_TYPES = ['full-time', 'part-time', 'internship', 'contract', 'remote']
