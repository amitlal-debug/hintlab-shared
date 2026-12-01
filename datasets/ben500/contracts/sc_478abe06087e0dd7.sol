 
pragma solidity ^0.8.0;

interface IPriceSource {
    function currentPrice() external view returns (uint256);
}

contract YieldFarmingCalculator {
    address public priceSource;

    constructor(address _priceSource) {
        priceSource = _priceSource;
    }

    function calculateYield(uint256 stakedAmount) public view returns (uint256) {
        uint256 price = IPriceSource(priceSource).currentPrice();
        require(price > 0, "Invalid price");
        return stakedAmount * price;
    }
}