 
pragma solidity ^0.8.0;

contract TokenDistributor {
    address public owner;
    mapping(address => uint256) public balances;

    modifier onlyOwner() {
        require(msg.sender == owner, "Not the owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    function distribute(address recipient, uint256 amount) external onlyOwner {
        require(recipient != address(0), "Invalid address");
        balances[recipient] += amount;
    }

    function claim() external {
        uint256 balance = balances[msg.sender];
        require(balance > 0, "No balance to claim");
        balances[msg.sender] = 0;
         
    }
}