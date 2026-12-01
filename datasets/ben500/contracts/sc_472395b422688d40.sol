 
pragma solidity ^0.8.0;

contract ProfitSplitter {
    mapping(address => uint256) public shares;
    uint256 public totalShares;
    uint256 public totalProfits;

    function addShareholder(address shareholder, uint256 amount) external {
        shares[shareholder] += amount;
        totalShares += amount;
    }

    function claimProfit(uint256 amount) external {
        require(shares[msg.sender] > 0, "No shares");
        require(amount <= totalProfits, "Insufficient profits");
        totalProfits -= amount;
         
    }
}