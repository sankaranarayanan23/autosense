function loginUser() {

    let role = document.getElementById("role").value;
    let userid = document.getElementById("userid").value;
    let password = document.getElementById("password").value;

    // Sample Login Database
    const users = {
        "Vehicle Owner": { id: "VN001", pass: "user123" },
        "Manufacturer": { id: "MFG001", pass: "manu123" },
        "Service Center": { id: "SC001", pass: "service123" }
    };

    // Check empty fields
    if (userid === "" || password === "") {
        alert("Please enter User ID and Password");
        return;
    }

    // Validate login
    if (userid === users[role].id && password === users[role].pass) {

        alert("Login Successful!");

        // Redirect based on role
        if (role === "Vehicle Owner") {
            window.location.href = "owner.html";
        }
        else if (role === "Manufacturer") {
            window.location.href = "manufacturer.html";
        }
        else if (role === "Service Center") {
            window.location.href = "service.html";
        }

    } else {
        alert("Invalid Login Credentials ❌");
    }
}
