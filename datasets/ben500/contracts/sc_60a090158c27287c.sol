 
pragma solidity ^0.8.0;

contract VotingSystem {
    address public admin;
    mapping(address => bool) public voters;

    constructor() {
        admin = msg.sender;
    }

    function addVoter(address voter) external {
        voters[voter] = true;
    }

    function removeVoter(address voter) external {
        voters[voter] = false;
    }
}