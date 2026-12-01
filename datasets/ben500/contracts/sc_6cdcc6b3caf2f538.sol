 
pragma solidity ^0.8.0;

contract CharityFund {
    mapping(address => uint256) public donations;

    function donate() external payable {
        donations[msg.sender] += msg.value;
    }

    function withdrawFunds() external {
        uint256 amount = donations[msg.sender];
        require(amount > 0, "No funds to withdraw");
        donations[msg.sender] = 0;
        payable(msg.sender).transfer(amount);
    }
}