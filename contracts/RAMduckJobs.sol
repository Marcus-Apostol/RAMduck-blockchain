// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * RAMduck Jobs + Contributor Registry v0.1
 * People register machines to offer compute power.
 * Owner (you) can assign jobs and mark them complete.
 * Credits are handled in the separate Credits contract.
 */

contract RAMduckJobs {
    address public owner;

    enum JobStatus { Open, Assigned, Running, Completed, Failed }

    struct Job {
        uint256 id;
        address submitter;
        string description;
        string modelType;
        uint256 creditBudget;
        JobStatus status;
        address[] assignees;
        uint256 createdAt;
        string resultHash; // IPFS or simple hash of result
    }

    struct Contributor {
        address wallet;
        string machineInfo; // e.g. "GPU: RTX 3060, 16GB RAM"
        uint256 registeredAt;
        uint256 reputation; // starts at 100
        bool active;
    }

    uint256 public nextJobId = 1;
    mapping(uint256 => Job) public jobs;
    mapping(address => Contributor) public contributors;
    address[] public contributorList;

    event ContributorRegistered(address indexed wallet, string machineInfo);
    event JobCreated(uint256 indexed jobId, address indexed submitter, uint256 creditBudget);
    event JobAssigned(uint256 indexed jobId, address[] assignees);
    event JobCompleted(uint256 indexed jobId, string resultHash);
    event JobFailed(uint256 indexed jobId);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    // Anyone can register their computer to offer power
    function registerContributor(string calldata machineInfo) external {
        require(bytes(machineInfo).length > 0, "Need machine info");
        if (!contributors[msg.sender].active) {
            contributorList.push(msg.sender);
        }
        contributors[msg.sender] = Contributor({
            wallet: msg.sender,
            machineInfo: machineInfo,
            registeredAt: block.timestamp,
            reputation: 100,
            active: true
        });
        emit ContributorRegistered(msg.sender, machineInfo);
    }

    function createJob(
        string calldata description,
        string calldata modelType,
        uint256 creditBudget
    ) external returns (uint256) {
        uint256 jobId = nextJobId++;
        jobs[jobId] = Job({
            id: jobId,
            submitter: msg.sender,
            description: description,
            modelType: modelType,
            creditBudget: creditBudget,
            status: JobStatus.Open,
            assignees: new address[](0),
            createdAt: block.timestamp,
            resultHash: ""
        });
        emit JobCreated(jobId, msg.sender, creditBudget);
        return jobId;
    }

    function assignJob(uint256 jobId, address[] calldata assignees) external onlyOwner {
        Job storage job = jobs[jobId];
        require(job.status == JobStatus.Open, "Job not open");
        job.assignees = assignees;
        job.status = JobStatus.Assigned;
        emit JobAssigned(jobId, assignees);
    }

    function completeJob(uint256 jobId, string calldata resultHash) external onlyOwner {
        Job storage job = jobs[jobId];
        require(
            job.status == JobStatus.Assigned || job.status == JobStatus.Running,
            "Invalid status"
        );
        job.status = JobStatus.Completed;
        job.resultHash = resultHash;
        emit JobCompleted(jobId, resultHash);
    }

    function failJob(uint256 jobId) external onlyOwner {
        jobs[jobId].status = JobStatus.Failed;
        emit JobFailed(jobId);
    }

    function getJob(uint256 jobId) external view returns (Job memory) {
        return jobs[jobId];
    }

    function getContributorCount() external view returns (uint256) {
        return contributorList.length;
    }

    function getContributor(address wallet) external view returns (Contributor memory) {
        return contributors[wallet];
    }
}
