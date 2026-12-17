/* Paise (integer) to a rupee string. Display only; no money maths happens here. */
export function rupees(paise) {
  const sign = paise < 0 ? "-" : "";
  const value = Math.abs(paise);
  const fraction = value % 100;
  const whole = (value - fraction) / 100;
  return `${sign}₹${whole.toLocaleString("en-IN")}.${String(fraction).padStart(2, "0")}`;
}
