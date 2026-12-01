 
pragma solidity ^0.8.0;

import "../Interfaces/IOracle.sol";

contract GasPriceOracle is IOracle {
    uint256 private price;

    function setPrice(uint256 _price) external {
        price = _price;
    }

    function latestAnswer() external view override returns (uint256) {
        return price;
    }
}