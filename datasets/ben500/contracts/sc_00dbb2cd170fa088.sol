 
pragma solidity 0.8.3;

contract LendingPool {
    uint256 public totalLent;

    function lend(uint256 amount) external {
        require(amount > 0, "Invalid amount");
        totalLent += amount;
    }

    function sync() external {
        totalLent = getLentBalance();
    }

    function getLentBalance() public view returns (uint256) {
        return totalLent;
    }
}