 
pragma solidity ^0.8.0;

interface IPriceOracle {
    function fetchNormalizedPrice() external view returns (uint256);
}

contract StableTokenManager {
    address public priceOracle;

    constructor(address _priceOracle) {
        priceOracle = _priceOracle;
    }

    function getStableTokenValue(uint256 amount) public view returns (uint256) {
        uint256 price = IPriceOracle(priceOracle).fetchNormalizedPrice();
        require(price > 0, "Price must be valid");
        return price * amount;
    }
}