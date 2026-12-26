const $ = id => document.getElementById(id);
let token = sessionStorage.getItem("demo-token"), registering = false;
const message = text => $("message").textContent = text;
async function api(path, body) {
  const response = await fetch("/api" + path, {method: body ? "POST" : "GET", headers: {"Content-Type":"application/json", ...(token ? {Authorization:"Bearer " + token} : {})}, ...(body ? {body:JSON.stringify(body)} : {})});
  const data = await response.json();
  if (!response.ok) throw Error(typeof data.detail === "string" ? data.detail : "Invalid input");
  return data;
}
function mode(value) {
  registering = value;
  $("name-field").hidden = !value;
  $("name").required = value;
  $("auth-submit").textContent = value ? "Register" : "Sign in";
  $("toggle").textContent = value ? "Back to sign in" : "Create account";
}
$("toggle").onclick = () => mode(!registering);
$("auth-form").onsubmit = async e => {
  e.preventDefault();
  try {
    const data = {email:$("email").value,password:$("password").value};
    if (registering) {
      await api("/auth/register",{...data,full_name:$("name").value});
      mode(false); message("Account created. Please sign in.");
    } else {
      token = (await api("/auth/login",data)).access_token;
      sessionStorage.setItem("demo-token",token);
      $("password").value = "";
      await dashboard(); message("");
    }
  } catch(e) { message(e.message); }
};
async function dashboard() {
  const [user, accounts, history] = await Promise.all([api("/auth/me"),api("/accounts/me"),api("/transactions/history")]);
  $("welcome").textContent = "Welcome, " + user.full_name;
  $("balance").textContent = "₹" + accounts[0].balance;
  $("account").textContent = "Account " + accounts[0].account_number;
  $("history").replaceChildren();
  for (const item of history) {
    const row = $("history").insertRow();
    for (const value of [item.transaction_type,item.amount,item.related_account || "—",new Date(item.created_at).toLocaleString()]) row.insertCell().textContent = value;
  }
  $("auth").hidden = true; $("dashboard").hidden = false;
}
$("action").onchange = () => { const transfer = $("action").value === "transfer"; $("recipient-field").hidden = !transfer; $("recipient").required = transfer; };
$("transaction-form").onsubmit = async e => {
  e.preventDefault();
  const button = e.target.querySelector("button"); button.disabled = true;
  try {
    const action = $("action").value, data = {amount:$("amount").value};
    if (action === "transfer") data.recipient_account_number = $("recipient").value;
    const result = await api("/transactions/" + action,data);
    await dashboard(); message(result.message); $("amount").value = "";
  } catch(e) { message(e.message); } finally { button.disabled = false; }
};
function logout() { token = null; sessionStorage.removeItem("demo-token"); $("auth").hidden = false; $("dashboard").hidden = true; message(""); }
$("logout").onclick = logout;
if (token) dashboard().catch(() => logout());
