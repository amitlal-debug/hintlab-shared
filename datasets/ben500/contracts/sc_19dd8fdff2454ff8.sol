 
pragma solidity ^0.8.0;

contract ProductRegistry {
    mapping(uint256 => address) public products;
    mapping(address => uint256) public reverseMapping;

    function registerProduct(uint256 id, address owner) external {
        require(products[id] == address(0), "Product ID already in use");
        require(reverseMapping[owner] == 0, "Owner already has a product");
        products[id] = owner;
        reverseMapping[owner] = id;
    }
}