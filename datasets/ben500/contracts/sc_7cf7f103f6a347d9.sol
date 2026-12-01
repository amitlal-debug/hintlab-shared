 
pragma solidity 0.8.3;

contract AccessManager {
    address public admin;
    mapping(address => bool) public accessList;

    constructor() {
        admin = msg.sender;
    }

    function grantAccess(address user) external {
        require(msg.sender == admin, "!admin");
        accessList[user] = true;
    }

    function revokeAccess(address user) external {
        require(msg.sender == admin, "!admin");
        accessList[user] = false;
    }

    function checkAccess(address user) external view returns (bool) {
        return accessList[user];
    }
}