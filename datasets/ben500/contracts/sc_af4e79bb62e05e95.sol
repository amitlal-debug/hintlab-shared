 
pragma solidity ^0.8.0;

contract ImmutableTokenPrice {
    uint256 public immutable price;

    constructor(uint256 _price) {
        require(_price > 0, "Price must be positive");
        price = _price;
    }

    function getPrice() public view returns (uint256) {
        return price;
    }
}