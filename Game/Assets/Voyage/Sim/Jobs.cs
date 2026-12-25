using System.Collections.Generic;

namespace Voyage.Sim
{
    /// <summary>Jobs offered in ports. (story owner) STUB: bodies are placeholders, signatures are fixed.</summary>
    public static partial class Jobs
    {
        public static List<JobState> Offers(string port) => new List<JobState>();
        public static List<JobState> Active => G.S.jobs.FindAll(j => j.status == JobStatus.Active);
        public static Result Accept(string port, JobState job) => Result.No("준비 중");
        public static Result Abandon(JobState job) => Result.No("준비 중");
        /// <summary>Hands in everything that can be handed in at this port; returns lines for the screen.</summary>
        public static List<string> Deliver(string port) => new List<string>();
    }
}
