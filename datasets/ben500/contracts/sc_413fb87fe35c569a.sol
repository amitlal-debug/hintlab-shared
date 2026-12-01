 
pragma solidity ^0.8.0;

interface IPriceOracle {
    function getPrice() external view returns (uint256);
}

contract LiquidityManager {
    address public oracle;

    constructor(address _oracle) {
        oracle = _oracle;
    }

    function calculateLiquidityValue(uint256 tokenAmount) public view returns (uint256) {
        uint256 price = IPriceOracle(oracle).getPrice();
        require(price > 0, "Invalid price");
        return (price * tokenAmount) / 1e8;
    }
}