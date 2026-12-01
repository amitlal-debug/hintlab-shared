 
pragma solidity ^0.8.0;

contract SimpleBank {
    mapping(address => uint256) public balances;
    uint256 public totalBankBalance;

    function deposit() external payable {
        balances[msg.sender] += msg.value;
        totalBankBalance += msg.value;
    }

    function withdraw(uint256 amount) external {
        require(balances[msg.sender] >= amount, "Insufficient balance");
        balances[msg.sender] -= amount;
        totalBankBalance -= amount;
        payable(msg.sender).transfer(amount);
    }
}