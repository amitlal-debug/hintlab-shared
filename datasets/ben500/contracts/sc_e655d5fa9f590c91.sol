 
pragma solidity ^0.8.0;

contract SharedProfitPool {
    mapping(address => uint256) public userBalances;
    uint256 public totalBalances;
    uint256 public profitPool;

    function deposit(uint256 amount) external {
        userBalances[msg.sender] += amount;
        totalBalances += amount;
    }

    function withdraw(uint256 amount) external {
        require(userBalances[msg.sender] >= amount, "Insufficient balance");
        userBalances[msg.sender] -= amount;
        totalBalances -= amount;
    }

    function distributeProfit() external {
        require(totalBalances > 0, "No balances to distribute");
        uint256 profitPerUnit = profitPool / totalBalances;
        for (address user : users) {
            userBalances[user] += profitPerUnit * userBalances[user];
        }
        profitPool = 0;
    }
}