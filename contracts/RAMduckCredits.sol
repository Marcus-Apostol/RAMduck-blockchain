// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * RAMduck Credits v0.1
 * Credits earned by contributing compute power.
 * Spent to run AI jobs on the network.
 * Owner-controlled for the first version (you control minting/rewards).
 */

contract RAMduckCredits {
    address public owner;
    mapping(address => uint256) public balanceOf;
    uint256 public totalSupply;

    event CreditsMinted(address indexed to, uint256 amount, string reason);
    event CreditsBurned(address indexed from, uint256 amount, string reason);
    event OwnershipTransferred(address indexed previousOwner, address indexed newOwner);

    modifier onlyOwner() {
        require(msg.sender == owner, "Not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function mint(address to, uint256 amount, string calldata reason) external onlyOwner {
        require(to != address(0), "Zero address");
        balanceOf[to] += amount;
        totalSupply += amount;
        emit CreditsMinted(to, amount, reason);
    }

    function burn(address from, uint256 amount, string calldata reason) external onlyOwner {
        require(balanceOf[from] >= amount, "Insufficient balance");
        balanceOf[from] -= amount;
        totalSupply -= amount;
        emit CreditsBurned(from, amount, reason);
    }

    function transferOwnership(address newOwner) external onlyOwner {
        require(newOwner != address(0), "Zero address");
        emit OwnershipTransferred(owner, newOwner);
        owner = newOwner;
    }

    function getBalance(address account) external view returns (uint256) {
        return balanceOf[account];
    }
}
