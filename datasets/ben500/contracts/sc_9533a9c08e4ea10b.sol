 
pragma solidity ^0.8.0;

interface IOracle {
    function getPrice() external view returns (uint256);
}

contract LendingPlatform {
    address public oracle;

    constructor(address _oracle) {
        oracle = _oracle;
    }

    function calculateInterest(uint256 loanAmount) public view returns (uint256) {
        uint256 price = IOracle(oracle).getPrice();
        require(price > 0, "Invalid price");
        return (loanAmount * price * 1e12) / 1e18;
    }
}