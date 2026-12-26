// Hands the pasted job description from the welcome modal to /resume/.
// sessionStorage keeps it out of URLs and server logs; it is cleared when the tab closes.

const KEY = "quickpeek:jd";
export const MIN_JD_LENGTH = 20;
export const MAX_JD_LENGTH = 8000;

export function saveJD(text) {
  try {
    sessionStorage.setItem(KEY, text.slice(0, MAX_JD_LENGTH));
    return true;
  } catch {
    return false; // storage disabled (private mode, blocked cookies)
  }
}

export function loadJD() {
  try {
    return sessionStorage.getItem(KEY) || "";
  } catch {
    return "";
  }
}

export const SAMPLE_JD = `Energy Engineer, Distributed Energy Resources

We're hiring an energy engineer to deploy behind-the-meter battery storage and smart
thermostats across commercial buildings in New York City. You will assess electrical panels,
coordinate electricians and vendors, analyze fleet data in Python and SQL (Snowflake), and
support LL87 energy audits, LEED and ENERGY STAR certifications. Experience with solar PV,
demand response and building energy modeling is a plus.`;
