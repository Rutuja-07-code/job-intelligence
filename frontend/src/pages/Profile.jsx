
import { useEffect, useState } from "react";
import Navbar from "../components/Navbar";

function Profile() {
  // Store profile and skills retrieved from backend
  const [profile, setProfile] = useState(null);
  const [skills, setSkills] = useState([]);

  // Store form input values
  const [fullName, setFullName] = useState("");
  const [newSkill, setNewSkill] = useState("");

  // Store loading and response messages
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const API_URL = "http://127.0.0.1:8000";

  // 1. GET PROFILE AND SKILLS
  async function fetchProfileData() {
    const token = localStorage.getItem("token");

    try {
      setLoading(true);
      setError("");

      // Get profile
      const profileResponse = await fetch(`${API_URL}/profile`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      // Profile does not exist
      if (profileResponse.status === 404) {
        setProfile(null);
        setSkills([]);
        return;
      }

      if (!profileResponse.ok) {
        throw new Error("Unable to retrieve profile.");
      }

      const profileData = await profileResponse.json();
      setProfile(profileData);
      setFullName(profileData.full_name);

      // Get skills
      const skillsResponse = await fetch(`${API_URL}/profile/skills`, {
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (!skillsResponse.ok) {
        throw new Error("Unable to retrieve skills.");
      }

      const skillsData = await skillsResponse.json();
      setSkills(skillsData);

    } catch (err) {
      setError(err.message);

    } finally {
      setLoading(false);
    }
  }

  // Execute when Profile component loads
  useEffect(() => {
    fetchProfileData();
  }, []);

  // 2. CREATE PROFILE
  async function handleCreateProfile(e) {
    e.preventDefault();

    const token = localStorage.getItem("token");

    try {
      setError("");
      setMessage("");

      const response = await fetch(`${API_URL}/profile`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          full_name: fullName.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to create profile.");
      }

      setProfile(data);
      setMessage("Profile created successfully!");

    } catch (err) {
      setError(err.message);
    }
  }

  // 3. ADD SKILL
  async function handleAddSkill(e) {
    e.preventDefault();

    if (!newSkill.trim()) {
      setError("Please enter a skill.");
      return;
    }

    const token = localStorage.getItem("token");

    try {
      setError("");
      setMessage("");

      const response = await fetch(`${API_URL}/profile/skills`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          name: newSkill.trim(),
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to add skill.");
      }

      setSkills((previousSkills) => [...previousSkills, data]);

      setNewSkill("");
      setMessage("Skill added successfully!");

    } catch (err) {
      setError(err.message);
    }
  }

  // 4. DELETE SKILL
  async function handleDeleteSkill(skillId) {
    const confirmed = window.confirm(
      "Are you sure you want to delete this skill?"
    );

    if (!confirmed) return;

    const token = localStorage.getItem("token");

    try {
      setError("");
      setMessage("");

      const response = await fetch(
        `${API_URL}/profile/skills/${skillId}`,
        {
          method: "DELETE",
          headers: {
            Authorization: `Bearer ${token}`,
          },
        }
      );

      const data = await response.json();

      if (!response.ok) {
        throw new Error(data.detail || "Unable to delete skill.");
      }

      setSkills((previousSkills) =>
        previousSkills.filter((skill) => skill.id !== skillId)
      );

      setMessage("Skill deleted successfully!");

    } catch (err) {
      setError(err.message);
    }
  }

  // Display loading message
  if (loading) {
    return (
      <div>
        <Navbar />
        <p>Loading profile...</p>
      </div>
    );
  }

  // 5. DISPLAY PROFILE AND SKILLS
  return (
    <div className="profile-page">
      <Navbar />

      <main className="profile-content">
        <h1>My Profile</h1>

        {error && <p>{error}</p>}
        {message && <p>{message}</p>}

        {!profile ? (
          <section>
            <h2>Create Your Profile</h2>

            <form onSubmit={handleCreateProfile}>
              <input
                type="text"
                placeholder="Enter your full name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                required
              />

              <button type="submit">Create Profile</button>
            </form>
          </section>
        ) : (
          <>
            <section>
              <h2>Personal Information</h2>

              <p>Name: {profile.full_name}</p>
              <p>Profile ID: {profile.id}</p>
            </section>

            <section>
              <h2>My Skills</h2>

              <form onSubmit={handleAddSkill}>
                <input
                  type="text"
                  placeholder="Enter a skill"
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                />

                <button type="submit">Add Skill</button>
              </form>

              {skills.length === 0 ? (
                <p>No skills added yet.</p>
              ) : (
                <ul>
                  {skills.map((skill) => (
                    <li key={skill.id}>
                      {skill.name}

                      <button
                        type="button"
                        onClick={() => handleDeleteSkill(skill.id)}
                      >
                        Remove
                      </button>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </>
        )}
      </main>
    </div>
  );
}

export default Profile;
